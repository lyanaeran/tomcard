"""
Flotte ennemie (Flotte) : les ennemis en combat (copies d'Ennemi) places sur la grille
ennemie (specs.md 3.1, 13.2.1). La classe recoit les
ennemis deja places ; la composition des flottes du parcours (quels ennemis selon le niveau, et
leur placement) est faite par les fonctions en bas de ce fichier (refonte-branchement.md 2,
decision 4 : memes regles que l'ancien moteur, avec les ennemis de la refonte).

Un ennemi sur plusieurs cases (Boss des pirates) est le meme objet range a plusieurs cases : il
n'est compte, touche et joue qu'une fois.
"""

import random
from dataclasses import dataclass
from fractions import Fraction

from src.gameplay.ennemi import Ennemi, PlacementEnnemi
from src.gameplay.position import Ligne, Position, Colonne

# Ordre de jeu des ennemis (decision utilisateur) : ligne avant puis arriere ; dans une ligne,
# colonne droite, milieu, gauche (la colonne gauche est en bas de l'ecran)
ORDRE_DE_JEU = tuple(
    Position(ligne, colonne)
    for ligne in (Ligne.AVANT, Ligne.ARRIERE)
    for colonne in (Colonne.DROITE, Colonne.MID, Colonne.GAUCHE)
)


class Flotte:
    """Les ennemis d'un combat, sur leurs cases."""

    def __init__(self, ennemis: dict[Position, Ennemi]):
        self._par_case = dict(ennemis)
        # Le placement ne change jamais pendant un combat : ennemis et cases calcules une fois
        self._ennemis: list[Ennemi] = []
        self._cases: list[list[Position]] = []
        for case in ORDRE_DE_JEU:
            ennemi = self._par_case.get(case)
            if ennemi is None:
                continue
            index = next((i for i, deja in enumerate(self._ennemis) if deja is ennemi), None)
            if index is None:
                self._ennemis.append(ennemi)
                self._cases.append([case])
            else:
                self._cases[index].append(case)
        for ennemi in self._ennemis:
            if ennemi.pv is None:
                raise ValueError(f"Ennemi {ennemi.id} : la flotte prend des ennemis en combat (pour_combat)")
            cases = self.cases_de(ennemi)
            if len(cases) != ennemi.emplacements:
                raise ValueError(f"Ennemi {ennemi.id} : {len(cases)} case(s) pour {ennemi.emplacements} emplacement(s)")
            if len({case.colonne for case in cases}) != 1:
                raise ValueError(f"Ennemi {ennemi.id} : ses cases doivent etre sur la meme colonne")
        if not self._par_case:
            raise ValueError("Une flotte a au moins un ennemi")

    @property
    def ennemis(self) -> list[Ennemi]:
        """Tous les ennemis, detruits compris, une fois chacun, dans l'ordre de jeu."""
        return list(self._ennemis)

    def ennemis_vivants(self) -> list[Ennemi]:
        """Ennemis vivants dans l'ordre de jeu (decision utilisateur, specs.md 13.2.1), sans ceux qui
        ont pris la fuite."""
        return [ennemi for ennemi in self.ennemis if not ennemi.est_detruit() and not ennemi.en_fuite]

    def ennemis_vivants_de_ligne(self, ligne: Ligne) -> list[Ennemi]:
        return [ennemi for ennemi in self.ennemis_vivants() if any(
            case.ligne == ligne for case in self.cases_de(ennemi)
        )]

    def ennemi_en(self, case: Position) -> Ennemi | None:
        """Ennemi vivant sur cette case, None si elle est vide ou si son ennemi est detruit."""
        ennemi = self._par_case.get(case)
        return None if ennemi is None or ennemi.est_detruit() else ennemi

    def cases_de(self, ennemi: Ennemi) -> list[Position]:
        index = next((i for i, deja in enumerate(self._ennemis) if deja is ennemi), None)
        if index is None:
            raise ValueError(f"Ennemi {ennemi.id} : absent de cette flotte")
        return list(self._cases[index])

    def cases_vivantes(self) -> list[Position]:
        return [case for case in ORDRE_DE_JEU if self.ennemi_en(case) is not None]

    def colonne_de(self, ennemi: Ennemi) -> Colonne:
        return self.cases_de(ennemi)[0].colonne

    def est_vide(self) -> bool:
        """Tous les ennemis sont detruits ou en fuite : victoire."""
        return not self.ennemis_vivants()


# --- Composition des flottes du parcours (refonte-branchement.md 2, decision 4) ---

# Difficulte d'un combat Prime (specs/refonte-ennemis.md, decisions utilisateur du 2026-11-28) :
# nombre d'ennemis et coefficient tires independamment, au moment des propositions du niveau, et
# connus du joueur avant de choisir. Coefficients ronds (pas de 0,5) : ×2 au plus jusqu'au niveau 5,
# ×3 jusqu'au niveau 9. Apres le niveau 10 : comme les niveaux 6 a 9, a definir (valeur inventee).
DERNIER_NIVEAU_DEBUT = 5
NOMBRES_ENNEMIS_DEBUT = (1, 2)
COEFFICIENTS_DEBUT = (Fraction(1), Fraction(3, 2), Fraction(2))
NOMBRES_ENNEMIS_SUITE = (1, 2, 3)
# x1 a x3 (decision utilisateur du 2026-11-28)
COEFFICIENTS_SUITE = (Fraction(1), Fraction(3, 2), Fraction(2), Fraction(5, 2), Fraction(3))
# Il y a toujours au moins une Prime a ce coefficient parmi celles d'un niveau (decision
# utilisateur du 2026-11-28 : le joueur a toujours un combat facile possible)
COEFFICIENT_GARANTI = Fraction(1)
# Barre de difficulte affichee au choix du niveau : vide a ×1, pleine a ×5 (decision utilisateur)
COEFFICIENT_BARRE_PLEINE = Fraction(5)
# Combat "Affronter les pirates" de l'Aventure Asteroides (specs.md 2.5)
NOMBRE_ENNEMIS_ASTEROIDES = 3
# Boss des niveaux multiples de 10 (specs.md 2.3/13) : un seul pour l'instant
ID_BOSS = "ENM_BOSS_PIRATES"
# Coefficient du Boss et des Asteroides : 1 (seules les Primes ont une difficulte tiree)
COEFFICIENT_PARCOURS = 1

CASES_AVANT = tuple(Position(Ligne.AVANT, colonne) for colonne in Colonne)
CASES_ARRIERE = tuple(Position(Ligne.ARRIERE, colonne) for colonne in Colonne)


@dataclass(frozen=True)
class DifficultePrime:
    """Difficulte d'un combat Prime, connue au choix du niveau : nombre d'ennemis et coefficient
    (combat.md 13.1.4) applique a chacun."""

    nombre_ennemis: int
    coefficient: Fraction

    @property
    def remplissage(self) -> float:
        """Part de la barre de difficulte remplie : 0 a ×1, 1 a COEFFICIENT_BARRE_PLEINE."""
        return float((self.coefficient - 1) / (COEFFICIENT_BARRE_PLEINE - 1))


def difficultes_possibles(niveau: int) -> list[DifficultePrime]:
    """Toutes les difficultes de Prime de ce niveau : chaque nombre d'ennemis avec chaque coefficient."""
    debut = niveau <= DERNIER_NIVEAU_DEBUT
    return [
        DifficultePrime(nombre, coefficient)
        for nombre in (NOMBRES_ENNEMIS_DEBUT if debut else NOMBRES_ENNEMIS_SUITE)
        for coefficient in (COEFFICIENTS_DEBUT if debut else COEFFICIENTS_SUITE)
    ]


def tirer_difficulte_prime(niveau: int, aleatoire: random.Random) -> DifficultePrime:
    """Nombre d'ennemis et coefficient d'une Prime de ce niveau, tires independamment (sans la
    garantie d'une Prime facile, qui porte sur les propositions d'un niveau)."""
    return aleatoire.choice(difficultes_possibles(niveau))


def tirer_difficultes_primes(niveau: int, nombre: int, aleatoire: random.Random) -> list[DifficultePrime]:
    """Difficultes de `nombre` Primes proposees au meme niveau, toutes differentes par le nombre
    d'ennemis ou le coefficient, dont au moins une a COEFFICIENT_GARANTI (decisions utilisateur du
    2026-11-28)."""
    if nombre == 0:
        return []
    possibles = difficultes_possibles(niveau)
    faciles = [d for d in possibles if d.coefficient == COEFFICIENT_GARANTI]
    garantie = aleatoire.choice(faciles)
    autres = aleatoire.sample([d for d in possibles if d != garantie], nombre - 1)
    tirage = [garantie, *autres]
    aleatoire.shuffle(tirage)
    return tirage


def ennemis_standard(modeles: dict[str, Ennemi]) -> list[Ennemi]:
    """Ennemis tirables au hasard : ceux d'une seule case (le Boss a sa flotte fixe)."""
    return [modele for modele in modeles.values() if modele.emplacements == 1]


def placer_ennemis(ennemis: list[Ennemi], aleatoire: random.Random) -> Flotte:
    """Place des ennemis d'une case selon leur preference (specs.md 13, comme
    l'ancien moteur) : les protecteurs d'abord a l'avant, puis les
    proteges a l'arriere, puis les autres a l'avant, sinon a l'arriere ; cases tirees au hasard
    dans chaque ligne. Au plus 6 ennemis."""
    if len(ennemis) > len(CASES_AVANT) + len(CASES_ARRIERE):
        raise ValueError(f"{len(ennemis)} ennemis pour {len(CASES_AVANT) + len(CASES_ARRIERE)} cases")
    if any(ennemi.emplacements != 1 for ennemi in ennemis):
        raise ValueError("placer_ennemis ne place que des ennemis d'une case")
    avant, arriere = list(CASES_AVANT), list(CASES_ARRIERE)
    aleatoire.shuffle(avant)
    aleatoire.shuffle(arriere)
    places: dict[Position, Ennemi] = {}
    reste = list(ennemis)
    for preference, ligne in ((PlacementEnnemi.PROTECTEUR_AVANT, avant), (PlacementEnnemi.PROTEGE_ARRIERE, arriere)):
        for ennemi in [e for e in reste if e.placement == preference]:
            if ligne:
                places[ligne.pop(0)] = ennemi
                reste.remove(ennemi)
    for ennemi in reste:
        places[(avant or arriere).pop(0)] = ennemi
    return Flotte(places)


def _tirer_ennemis(
    modeles: dict[str, Ennemi], nombre: int, aleatoire: random.Random, coefficient: Fraction | int = COEFFICIENT_PARCOURS
) -> list[Ennemi]:
    """`nombre` ennemis standard tires au hasard (avec remise), prets pour le combat."""
    pool = ennemis_standard(modeles)
    return [aleatoire.choice(pool).pour_combat(coefficient) for _ in range(nombre)]


def flotte_prime(modeles: dict[str, Ennemi], difficulte: DifficultePrime, aleatoire: random.Random) -> Flotte:
    """Flotte d'un combat Prime : ennemis tires au hasard selon sa difficulte, et places."""
    ennemis = _tirer_ennemis(modeles, difficulte.nombre_ennemis, aleatoire, difficulte.coefficient)
    return placer_ennemis(ennemis, aleatoire)


def flotte_asteroides(modeles: dict[str, Ennemi], aleatoire: random.Random) -> Flotte:
    """Flotte du choix "Affronter les pirates" : NOMBRE_ENNEMIS_ASTEROIDES ennemis tires et places
    (placement prefere respecte, decision 4)."""
    return placer_ennemis(_tirer_ennemis(modeles, NOMBRE_ENNEMIS_ASTEROIDES, aleatoire), aleatoire)


def flotte_boss(modeles: dict[str, Ennemi]) -> Flotte:
    """Flotte du Boss : le Boss des pirates seul, sur les deux cases de la colonne du milieu."""
    boss = modeles[ID_BOSS].pour_combat(COEFFICIENT_PARCOURS)
    return Flotte({Position(Ligne.AVANT, Colonne.MID): boss, Position(Ligne.ARRIERE, Colonne.MID): boss})
