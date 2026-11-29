"""
Ennemi (Ennemi) : modele de donnees issu de la refonte des
ennemis (specs.md 13). Source de verite : config/ennemis.json
(charger_ennemis). Seul modele d'ennemi du jeu depuis la suppression de l'ancien moteur (PR 4
du branchement).

Principes :
- un CYCLE D'ACTIONS remplace la frequence et le tour de depart : une etape par tour ennemi, dans
  l'ordre, puis retour a la premiere ; une etape est une liste d'effets joues le meme tour ;
  l'intention affichee est simplement l'etape courante ;
- les effets renvoient a des VALEURS NOMMEES de l'ennemi, comme les cartes ; chaque valeur a une
  augmentation (de combien, tous les combien de tours) et un COEFFICIENT de difficulte (>= 1,
  donne a la creation pour le combat) multiplie base, augmentations et PV, arrondi a l'inferieur ;
- bouclier, incendie et renvoi sont des STATUTS (statut.py, specs.md 3.5),
  partages avec Module ; ils s'eteignent a la fin du tour du joueur (fin_du_tour_du_joueur) ;
- Miroir pose un RENVOI (plus un bouclier) : cumulable, il dure jusqu'au debut du tour ennemi
  suivant.

Comme Module, la meme classe sert de modele (lu dans le JSON) et d'ennemi en combat : le combat
travaille sur une copie (pour_combat), le modele n'est jamais modifie. Le numero de tour n'est pas
dans l'ennemi : c'est le combat qui le tient (il passe au tour suivant au debut du tour du joueur,
a partir du tour 2) et le donne pour lire une valeur (valeur, valeurs_au_tour).
"""

import dataclasses
import json
import math
from dataclasses import dataclass, field
from enum import Enum, auto
from fractions import Fraction
from pathlib import Path

from src.gameplay.statut import Encaissement, Statut, Statuts

FICHIER_ENNEMIS = Path(__file__).resolve().parents[2] / "config" / "ennemis.json"

# Cles autorisees dans config/ennemis.json : une cle inconnue est refusee au chargement
CLES_ENNEMI = {"id", "nom", "image", "taille", "emplacements", "placement", "pv", "valeurs", "actions", "fuit"}
CLES_VALEUR = {"base", "augmentation", "tous_les"}
CLES_EFFET = {"nature", "valeur", "cible", "repetitions"}


def _verifier_cles(entree: dict, autorisees: set[str], ou: str) -> None:
    inconnues = entree.keys() - autorisees
    if inconnues:
        raise ValueError(f"{ou} : cles inconnues {sorted(inconnues)}")


class PlacementEnnemi(Enum):
    """Ligne preferee de l'ennemi dans la flotte (specs.md 3.2) ; absent si indifferent."""

    # Se place devant un autre ennemi pour le proteger (Petit Jean)
    PROTECTEUR_AVANT = auto()
    # Se place derriere un autre ennemi, protege (Le nettoyeur)
    PROTEGE_ARRIERE = auto()


class NatureEffetEnnemi(Enum):
    """Ce que fait un effet d'ennemi ; `valeur` designe la valeur nommee de l'ennemi utilisee."""

    # Inflige `valeur` degats a chaque module touche (apres son bouclier)
    ATTAQUE = auto()
    # Pose le statut BOUCLIER d'intensite `valeur`
    BOUCLIER = auto()
    # Pose le statut RENVOI d'intensite `valeur` (Miroir)
    RENVOI = auto()
    # Pose le statut INCENDIE d'intensite `valeur` sur un module du joueur (L'Incendiaire) : il brule
    # a la fin du tour ennemi, absorbe par le bouclier du module (combat.md 3.5.2)
    INCENDIE = auto()
    # Pose le statut VERROUILLAGE d'intensite `valeur` sur un module du joueur (Le Saboteur) : chaque
    # attaque d'ennemi qu'il recoit fait +intensite, -1 a la fin de chaque tour ennemi
    VERROUILLAGE = auto()
    # Rend `valeur` PV a un ennemi (Le Mecano), sans depasser ses PV max
    REPARATION = auto()

    @property
    def statut_pose(self) -> Statut | None:
        """Statut pose sur la cible, None pour une attaque ou une reparation."""
        return {
            NatureEffetEnnemi.BOUCLIER: Statut.BOUCLIER,
            NatureEffetEnnemi.RENVOI: Statut.RENVOI,
            NatureEffetEnnemi.INCENDIE: Statut.INCENDIE,
            NatureEffetEnnemi.VERROUILLAGE: Statut.VERROUILLAGE,
        }.get(self)

    @property
    def vise_le_joueur(self) -> bool:
        """Effet sur les modules du joueur (sinon sur un ennemi)."""
        return self in (NatureEffetEnnemi.ATTAQUE, NatureEffetEnnemi.INCENDIE, NatureEffetEnnemi.VERROUILLAGE)


class CibleEffetEnnemi(Enum):
    """Ce que touche un effet d'ennemi."""

    # Le module vivant le plus proche (meme regle que ciblage.py:module_cible_par_ennemi)
    PROXIMITE = auto()
    # Tous les modules vivants du joueur
    TOUS_MODULES = auto()
    # L'ennemi qui joue l'effet
    SOI_MEME = auto()
    # Un ennemi de la ligne avant de la flotte (lui-meme compris), sinon de la ligne arriere
    # (Miroir : il se protege lui-meme s'il est seul)
    ALLIE_AVANT_SINON_ARRIERE = auto()
    # Le module principal du joueur, ou qu'il soit (Le Tireur d'elite)
    PRINCIPAL = auto()
    # L'ennemi vivant qui a perdu le plus de PV, lui-meme compris (Le Mecano) ; a egalite, le premier
    # dans l'ordre de jeu
    ALLIE_LE_PLUS_ABIME = auto()

    @property
    def vise_le_joueur(self) -> bool:
        return self in (CibleEffetEnnemi.PROXIMITE, CibleEffetEnnemi.TOUS_MODULES, CibleEffetEnnemi.PRINCIPAL)


@dataclass(frozen=True)
class ValeurEnnemi:
    """Une valeur nommee d'un ennemi (degats, bouclier...) et son augmentation avec le temps."""

    # Valeur au tour 1, avant coefficient
    base: int
    # Ajout a chaque palier (0 : valeur fixe)
    augmentation: int = 0
    # Nombre de tours entre deux paliers (rythme, jamais multiplie par le coefficient)
    tous_les: int = 1

    def __post_init__(self):
        if self.base < 0 or self.augmentation < 0:
            raise ValueError("base et augmentation doivent etre positives ou nulles")
        if self.tous_les < 1:
            raise ValueError("tous_les doit valoir au moins 1")

    def au_tour(self, tour: int, coefficient: Fraction = Fraction(1)) -> int:
        """Valeur au tour donne (1 = premier tour du combat) : arrondi_inferieur((base +
        augmentation x paliers) x coefficient), paliers = (tour - 1) // tous_les
        (specs.md 13.1.3)."""
        if tour < 1:
            raise ValueError(f"tour doit valoir au moins 1 ({tour})")
        paliers = (tour - 1) // self.tous_les
        return math.floor((self.base + self.augmentation * paliers) * coefficient)


@dataclass(frozen=True)
class EffetEnnemi:
    """Un effet d'une etape du cycle. Ne contient aucun nombre a part les repetitions : `valeur`
    est le NOM d'une valeur de l'ennemi, lue au moment de jouer (Ennemi.valeur)."""

    nature: NatureEffetEnnemi
    # Nom de la valeur de l'ennemi utilisee par l'effet
    valeur: str
    cible: CibleEffetEnnemi
    # Nombre de fois que l'effet est joue dans l'etape, avec la meme valeur (Le nettoyeur : 2)
    repetitions: int = 1

    def __post_init__(self):
        if self.repetitions < 1:
            raise ValueError("repetitions doit valoir au moins 1")
        if self.nature.vise_le_joueur != self.cible.vise_le_joueur:
            raise ValueError(f"{self.nature.name} ne peut pas viser {self.cible.name}")

    @classmethod
    def depuis_dict(cls, entree: dict) -> "EffetEnnemi":
        """Effet a partir d'une entree d'une etape de "actions" dans config/ennemis.json."""
        _verifier_cles(entree, CLES_EFFET, f"Effet {entree.get('nature')}")
        return cls(
            nature=NatureEffetEnnemi[entree["nature"]],
            valeur=entree["valeur"],
            cible=CibleEffetEnnemi[entree["cible"]],
            repetitions=entree.get("repetitions", 1),
        )


@dataclass(eq=False)
class Ennemi:
    """Un ennemi de la refonte. eq=False : deux ennemis du meme type dans une flotte sont
    distincts."""

    # --- Modele : lu dans config/ennemis.json ---

    # Identifiant du type d'ennemi (ex. "ENM_PAT_LE_PIRATE")
    id: str
    # Nom affiche en jeu (texte affiche : accents autorises, cf. CLAUDE.md)
    nom: str
    # Chemin de l'image (assets/ennemis/)
    image: str
    # PV avant coefficient
    pv_base: int
    # Valeurs nommees (ex. {"degats": ValeurEnnemi(5, 1, 3)})
    valeurs: dict[str, ValeurEnnemi]
    # Cycle d'actions : une etape (tuple d'effets) par tour ennemi, puis retour a la premiere
    actions: tuple[tuple[EffetEnnemi, ...], ...]
    # Taille S/M/L, informative (combat.md 3.2)
    taille: str = "S"
    # Nombre de cases occupees dans la flotte (Boss des pirates : 2)
    emplacements: int = 1
    # Ligne preferee, None si indifferent
    placement: PlacementEnnemi | None = None
    # Fuit s'il ne reste que des ennemis qui fuient, a partir du tour TOUR_DE_FUITE du combat
    # (Le Mecano, Petit Jean : decision utilisateur du 2026-11-28, contre les combats sans fin)
    fuit: bool = False

    # --- Etat en combat : sur la copie de combat seulement ---

    # Coefficient de difficulte (>= 1), fixe a la creation de la copie de combat
    coefficient: Fraction = Fraction(1)
    # PV max et PV du combat (pv_base x coefficient, arrondi a l'inferieur) ; None hors combat
    pv_max: int | None = None
    pv: int | None = None
    # Position dans le cycle d'actions : index dans `actions` de l'etape jouee au prochain tour
    # ennemi (l'intention affichee), avance par avancer_cycle
    etape: int = 0
    # Statuts en cours (bouclier, incendie, renvoi...), partages avec les modules (statut.py)
    statuts: Statuts = field(default_factory=Statuts)
    # A pris la fuite : il n'est plus en jeu, mais n'est pas detruit (il ne rapporte pas d'Argent)
    en_fuite: bool = False

    def __post_init__(self):
        self.actions = tuple(tuple(etape) for etape in self.actions)
        if self.pv_base < 1:
            raise ValueError(f"Ennemi {self.id} : pv doit valoir au moins 1")
        if self.emplacements < 1:
            raise ValueError(f"Ennemi {self.id} : emplacements doit valoir au moins 1")
        # Une etape peut etre vide : l'ennemi se prepare (Le Gros Canon, decision du 2026-11-28)
        if not self.actions:
            raise ValueError(f"Ennemi {self.id} : le cycle doit avoir au moins une etape")
        for etape in self.actions:
            for effet in etape:
                if effet.valeur not in self.valeurs:
                    raise ValueError(f"Ennemi {self.id} : valeur inconnue '{effet.valeur}'")

    # --- Creation pour un combat ---

    def pour_combat(self, coefficient: float | Fraction = 1) -> "Ennemi":
        """Copie de cet ennemi pour un combat, avec son coefficient de difficulte (au moins 1,
        decision utilisateur) : PV pleins, debut du cycle, aucun etat de combat."""
        # Fraction(str(...)) : 1.15 x 20 vaut exactement 23, sans erreur d'arrondi des flottants
        coefficient = Fraction(str(coefficient))
        if coefficient < 1:
            raise ValueError(f"Ennemi {self.id} : le coefficient doit valoir au moins 1 ({coefficient})")
        pv_max = math.floor(self.pv_base * coefficient)
        return dataclasses.replace(
            self, coefficient=coefficient, pv_max=pv_max, pv=pv_max, etape=0, statuts=Statuts(), en_fuite=False,
        )

    # --- Valeurs et cycle ---

    def valeur(self, nom: str, tour: int) -> int:
        """Valeur nommee au tour donne du combat (tenu par le combat, pas par l'ennemi),
        augmentation et coefficient compris."""
        return self.valeurs[nom].au_tour(tour, self.coefficient)

    def valeurs_au_tour(self, tour: int) -> dict[str, int]:
        return {nom: self.valeur(nom, tour) for nom in self.valeurs}

    @property
    def etape_courante(self) -> tuple[EffetEnnemi, ...]:
        """Etape jouee au prochain tour ennemi : c'est l'intention affichee au joueur."""
        return self.actions[self.etape]

    def avancer_cycle(self) -> None:
        """Apres avoir joue l'etape courante : passe a la suivante, ou revient a la premiere."""
        self.etape = (self.etape + 1) % len(self.actions)

    # --- Combat ---

    def est_detruit(self) -> bool:
        return self.pv is not None and self.pv <= 0

    def _verifier_en_combat(self) -> None:
        """Les methodes de combat ne s'appellent que sur une copie de combat (pour_combat)."""
        if self.pv is None:
            raise ValueError(f"Ennemi {self.id} : hors combat, utiliser sa copie de combat (pour_combat)")

    def subir_degats(self, degats: int) -> Encaissement:
        """Encaisse une attaque a travers les statuts (leurre, renvoi, bouclier : Statuts.
        encaisser_attaque). Renvoie le detail, dont les degats a renvoyer a l'attaquant."""
        self._verifier_en_combat()
        encaissement = self.statuts.encaisser_attaque(degats)
        self._perdre_pv(encaissement.degats_pv)
        return encaissement

    def _perdre_pv(self, degats: int) -> None:
        self.pv = max(0, self.pv - degats)

    def fin_du_tour_du_joueur(self) -> Encaissement:
        """L'incendie frappe puis les statuts s'eteignent (Statuts.fin_de_tour). Renvoie le detail
        des degats d'incendie."""
        self._verifier_en_combat()
        encaissement = self.statuts.fin_de_tour()
        self._perdre_pv(encaissement.degats_pv)
        return encaissement

    # --- Lecture JSON (format de config/ennemis.json) ---

    @classmethod
    def depuis_dict(cls, entree: dict) -> "Ennemi":
        """Modele d'ennemi a partir d'une entree de config/ennemis.json ; toute erreur de
        lecture est signalee avec l'id de l'ennemi."""
        ennemi = f"Ennemi {entree.get('id', '?')}"
        _verifier_cles(entree, CLES_ENNEMI, ennemi)
        try:
            valeurs = {}
            for nom, valeur in entree["valeurs"].items():
                if not isinstance(valeur, dict):
                    raise ValueError(f"{ennemi}, valeur '{nom}' : objet attendu, ex. {{\"base\": 5}}")
                _verifier_cles(valeur, CLES_VALEUR, f"{ennemi}, valeur '{nom}'")
                valeurs[nom] = ValeurEnnemi(**valeur)
            placement = entree.get("placement")
            return cls(
                id=entree["id"],
                nom=entree["nom"],
                image=entree["image"],
                pv_base=entree["pv"],
                valeurs=valeurs,
                actions=tuple(tuple(EffetEnnemi.depuis_dict(effet) for effet in etape) for etape in entree["actions"]),
                taille=entree.get("taille", "S"),
                emplacements=entree.get("emplacements", 1),
                placement=PlacementEnnemi[placement] if placement else None,
                fuit=entree.get("fuit", False),
            )
        except KeyError as erreur:
            raise ValueError(f"{ennemi} : cle manquante ou inconnue {erreur}") from erreur
        except (TypeError, ValueError) as erreur:
            if str(erreur).startswith(ennemi):
                raise
            raise ValueError(f"{ennemi} : {erreur}") from erreur


def charger_ennemis(fichier: Path = FICHIER_ENNEMIS) -> dict[str, Ennemi]:
    """Charge config/ennemis.json. Renvoie un dict id d'ennemi -> modele d'ennemi ; un id en
    double est refuse."""
    donnees = json.loads(fichier.read_text(encoding="utf-8"))
    ennemis = {}
    for entree in donnees["ennemis"]:
        ennemi = Ennemi.depuis_dict(entree)
        if ennemi.id in ennemis:
            raise ValueError(f"config/ennemis.json : ennemi {ennemi.id} en double")
        ennemis[ennemi.id] = ennemi
    return ennemis
