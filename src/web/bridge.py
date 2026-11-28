"""
Pont entre le JS de la page web et le moteur de jeu Python (src/gameplay/), execute tel quel
dans le navigateur via Pyodide. Aucune regle de jeu ici : ce fichier ne fait que traduire l'etat
du gameplay en JSON (presentation comprise : popups, phrases du journal mises en forme cote JS a
partir des memes champs) et router les actions du joueur.

Combat : moteur de la refonte (Combat, specs.md 3), branche au parcours depuis la
PR 1 (specs/refonte-branchement.md). Le combat de demonstration n'existe plus : on ne joue que par
le parcours (decision utilisateur, 2026-11-12).
"""

import functools
import json
import random
import sys

sys.path.insert(0, "/repo")

from src.gameplay import deroulement
from src.gameplay.carte import (
    FICHIER_CARTES,
    Camp,
    Carte,
    CategorieCarte,
    CibleCarte,
    Jouabilite,
    RareteCarte,
    cartes_vers_texte_json,
    charger_cartes,
)
from src.gameplay.combat import ELECTRICITE_PAR_TOUR, NatureEvenement
from src.gameplay.ennemi import CibleEffetEnnemi, Ennemi
from src.gameplay.module import Module, charger_modules, verifier_modules_de_la_carte
from src.gameplay.partie import (
    COUT_ACTION_STATION_SERVICE,
    COUT_METTRE_AUX_NORMES,
    DEGATS_ASTEROIDES,
    PV_AMELIORATION,
    PV_REPARATION,
    PV_REPARATION_VAISSEAU,
    CartePossedee,
    ajouter_carte,
    ameliorer_module,
    ameliorer_module_aventure,
    combat_aventure_asteroides,
    combat_depuis_partie,
    deck_de_la_partie,
    demarrer_aventure_police,
    deplacer_module,
    est_admin,
    detourner_aventure_police,
    lire_sauvegarde,
    marquer_terminee,
    mettre_a_jour_module,
    modules_de_la_partie,
    nouveau_profil,
    nouvelle_partie,
    partie_depuis_json,
    partie_vers_json,
    payer_mise_aux_normes,
    profil_vers_json,
    reparer_principal,
    reparer_vaisseau,
    retirer_carte,
    second_choc_asteroides,
    subir_degats_principal,
)
from src.gameplay.position import Ligne, Position, Colonne
from src.gameplay.statut import Statut
from src.gameplay.vaisseau import CASES_PAR_EMPLACEMENT

# Image du principal recadree pour une case de la taille des autres modules (Station service,
# accueil joueur) ; dans le combat, le principal garde son image entiere (le vaisseau)
IMAGE_CASE_PRINCIPAL = "assets/modules/principal_avant.png"

# Cases du joueur : le principal occupe les deux cases de la colonne du milieu
IDS_MODULES = {
    "AV_G": Position(Ligne.AVANT, Colonne.GAUCHE),
    "AV_D": Position(Ligne.AVANT, Colonne.DROITE),
    "AR_G": Position(Ligne.ARRIERE, Colonne.GAUCHE),
    "AR_D": Position(Ligne.ARRIERE, Colonne.DROITE),
}
CASE_PRINCIPAL = Position(Ligne.AVANT, Colonne.MID)
# Emplacement d'un module (Module.emplacement) -> id de case
IDS_PAR_EMPLACEMENT = {"base": "base", "avant_gauche": "AV_G", "avant_droite": "AV_D", "arriere_gauche": "AR_G", "arriere_droite": "AR_D"}
IDS_ENNEMIS = {
    "AV_G": Position(Ligne.AVANT, Colonne.GAUCHE),
    "AV_M": Position(Ligne.AVANT, Colonne.MID),
    "AV_D": Position(Ligne.AVANT, Colonne.DROITE),
    "AR_G": Position(Ligne.ARRIERE, Colonne.GAUCHE),
    "AR_M": Position(Ligne.ARRIERE, Colonne.MID),
    "AR_D": Position(Ligne.ARRIERE, Colonne.DROITE),
}
_PAIRES_CASES_ENNEMIES = (("AV_G", "AR_G"), ("AV_M", "AR_M"), ("AV_D", "AR_D"))

# Version du contrat entre bridge.py et src/web/app.js : doit etre egale a VERSION_CACHE (app.js),
# verifie au demarrage par app.js (versionsAccordees) et par tests/test_architecture.py
VERSION_WEB = "115"

combat = None
# Taille du journal deja transmise : les popups d'une action sont calcules a partir des seules
# entrees ajoutees depuis (combat.journal[n:])
taille_journal_transmise = 0
# Etat de resolution de l'Aventure "Police" en cours (EtatAventurePolice), possede par le gameplay
etat_aventure_police = None


@functools.cache
def _modeles_cartes() -> dict[str, Carte]:
    """Modeles de cartes lus une seule fois (config/cartes.json). Jamais modifies : chaque
    carte affichee ou ajoutee est une copie (Carte.copie)."""
    return charger_cartes()


def _noms_modules_partie(partie) -> dict[str, str]:
    """Exemplaire de module ("M2") -> nom affiche, pour dire a quel module une carte appartient."""
    return {module.exemplaire: module.nom for module in modules_de_la_partie(partie)}


# --- Cartes (hors combat et en combat) ---


def _carte_json(carte: Carte, nom_module: str | None = None) -> dict:
    """Une carte, telle que l'affichent tous les ecrans : texte de cartes.json avec les valeurs
    actuelles (description_affichee), cout, munitions, lancements, mot-cle Persistante."""
    return {
        "id_carte": carte.id,
        "module": carte.exemplaire_module,
        "module_nom": nom_module,
        "nom": carte.nom,
        "image": carte.image,
        "cout": carte.cout,
        "rarete": carte.rarete.name,
        "categorie": carte.categorie.name,
        "description": carte.description_affichee(),
        "munitions_base": carte.munitions_base,
        "munitions_restantes": carte.munitions_restantes,
        "lancements": carte.lancements_actuels,
        "persistante": carte.persistante,
    }


def _cartes_regroupees_json(cartes: list[Carte], noms_modules: dict[str, str]) -> list[dict]:
    """Regroupe les exemplaires identiques (meme carte, meme module) en une entree avec quantite."""
    groupes: dict[tuple[str, str | None], list[Carte]] = {}
    for carte in cartes:
        groupes.setdefault((carte.id, carte.exemplaire_module), []).append(carte)
    resultat = []
    for exemplaires in groupes.values():
        entree = _carte_json(exemplaires[0], noms_modules.get(exemplaires[0].exemplaire_module))
        entree["quantite"] = len(exemplaires)
        resultat.append(entree)
    return resultat


def _carte_proposee(id_carte: str, exemplaire_module: str) -> Carte:
    """Carte choisie par le joueur parmi celles proposees (JS renvoie son id et son module)."""
    return _modeles_cartes()[id_carte].copie(exemplaire_module=exemplaire_module)


# --- Combat : cases ---


def _id_case_module(module: Module) -> str | None:
    return IDS_PAR_EMPLACEMENT.get(module.emplacement)


def _id_case_ennemi(ennemi: Ennemi) -> str | None:
    """Case Avant de la colonne pour un ennemi sur deux cases (le Boss), sinon sa case."""
    cases = combat.flotte.cases_de(ennemi)
    case = next((c for c in cases if c.ligne == Ligne.AVANT), cases[0])
    return next(id_case for id_case, position in IDS_ENNEMIS.items() if position == case)


def _id_case_entite(entite) -> tuple[str | None, str]:
    if isinstance(entite, Module):
        return _id_case_module(entite), "allie"
    return _id_case_ennemi(entite), "ennemi"


def _position_case(id_case: str, camp: str, carte: Carte) -> Position:
    """Position a passer a Combat.jouer_carte pour la case touchee. Une entite sur deux cases
    (principal, Boss) n'a qu'un id de case cote affichage : on prend celle de ses cases que le
    gameplay accepte pour cette carte (cibles_possibles ; ex. Ligne arriere sur le Boss = sa case
    Arriere), sinon sa case affichee."""
    if camp == "allie":
        affichee = CASE_PRINCIPAL if id_case == "base" else IDS_MODULES[id_case]
        module = combat.vaisseau.module_en(affichee)
        cases = list(CASES_PAR_EMPLACEMENT[module.emplacement]) if module else [affichee]
    else:
        affichee = IDS_ENNEMIS[id_case]
        ennemi = combat.flotte.ennemi_en(affichee)
        cases = combat.flotte.cases_de(ennemi) if ennemi else [affichee]
    valides = combat.cibles_possibles(carte)
    return next((case for case in cases if case in valides), affichee)


def _ids_cases(positions: list[Position], camp: Camp) -> list[str]:
    """Ids des cases valides d'une carte (cibles_possibles), sans doublon (principal, Boss)."""
    ids = []
    for position in positions:
        if camp == Camp.JOUEUR:
            module = combat.vaisseau.module_en(position)
            id_case = _id_case_module(module) if module else None
        else:
            ennemi = combat.flotte.ennemi_en(position)
            id_case = _id_case_ennemi(ennemi) if ennemi else None
        if id_case is not None and id_case not in ids:
            ids.append(id_case)
    return ids


# --- Combat : etat ---


def _statuts_json(entite) -> dict:
    statuts = entite.statuts
    return {
        "bouclier": statuts[Statut.BOUCLIER],
        "incendie": statuts[Statut.INCENDIE],
        "renvoi": statuts[Statut.RENVOI],
        "leurre": statuts[Statut.LEURRE] > 0,
        "surcharge": statuts[Statut.SURCHARGE],
        "surcharge_figee": Statut.SURCHARGE in statuts.figes,
        "verrouillage": statuts[Statut.VERROUILLAGE],
    }


def _menaces(intentions) -> dict[int, list[dict]]:
    """Attaques prevues au prochain tour ennemi, par module vise (id de l'objet module), d'apres
    Combat.modules_vises. Sert a marquer les modules vises."""
    menaces: dict[int, list[dict]] = {}
    for intention in intentions:
        for effet in intention.effets:
            for module in combat.modules_vises(effet):
                menaces.setdefault(id(module), []).append(
                    {
                        "ennemi": intention.ennemi.nom, "valeur": effet.valeur, "repetitions": effet.effet.repetitions,
                        "nature": effet.effet.nature.name,
                    }
                )
    return menaces


def _module_json(module: Module | None, id_case: str, menaces: dict | None = None) -> dict | None:
    if module is None:
        return None
    hors_service = sum(carte.exemplaire_module == module.exemplaire for carte in combat.deck.hors_service)
    return {
        "id": id_case,
        "nom": module.nom,
        "pv": module.pv_combat,
        "pv_max": module.pv_max,
        "detruit": module.est_detruit(),
        "image": module.image,
        "principal": module.principal,
        "hors_service": hors_service,
        # Attaques qui le visent au prochain tour ennemi (cf. _menaces)
        "menaces": (menaces or {}).get(id(module), []),
        **_statuts_json(module),
    }


def _effet_ennemi_json(effet, valeur: int, ennemi: Ennemi, cible_prevue=None) -> dict:
    """Un effet d'etape ennemie avec sa valeur au tour en cours. `cible` : "MODULE" (module prevu,
    nom et case), "TOUS" (tous les modules), "SOI" (l'ennemi lui-meme), "ALLIE" (un allie tire au
    moment de jouer), "ALLIE_ABIME" (l'allie le plus abime, nom prevu) ; cible_nom / cible_id
    renseignes pour un module prevu, cible_nom seul pour l'allie le plus abime."""
    if effet.cible == CibleEffetEnnemi.TOUS_MODULES:
        cible = "TOUS"
    elif effet.cible == CibleEffetEnnemi.SOI_MEME:
        cible = "SOI"
    elif effet.cible == CibleEffetEnnemi.ALLIE_AVANT_SINON_ARRIERE:
        cible = "ALLIE"
    elif effet.cible == CibleEffetEnnemi.ALLIE_LE_PLUS_ABIME:
        cible = "ALLIE_ABIME"
    else:
        cible = "MODULE"
    resultat = {
        "nature": effet.nature.name,
        "valeur": valeur,
        "repetitions": effet.repetitions,
        "cible": cible,
        "cible_nom": None,
        "cible_id": None,
    }
    if cible == "MODULE" and isinstance(cible_prevue, Module):
        resultat["cible_nom"] = cible_prevue.nom
        resultat["cible_id"] = _id_case_module(cible_prevue)
    elif cible == "ALLIE_ABIME" and isinstance(cible_prevue, Ennemi):
        resultat["cible_nom"] = cible_prevue.nom
    return resultat


def _ennemi_json(ennemi: Ennemi | None, id_case: str, intentions: dict, fusionne: bool = False) -> dict | None:
    if ennemi is None:
        return None
    intention = intentions.get(id(ennemi))
    return {
        "id": id_case,
        "nom": ennemi.nom,
        "pv": ennemi.pv,
        "pv_max": ennemi.pv_max,
        "detruit": ennemi.est_detruit(),
        "image": ennemi.image,
        "fusionne": fusionne,
        **_statuts_json(ennemi),
        # Prochaine etape (ce qu'il jouera a son tour), vide si detruit
        "intention": [
            _effet_ennemi_json(effet.effet, effet.valeur, ennemi, effet.cible_prevue) for effet in intention.effets
        ] if intention else [],
    }


def _ennemis_json(intentions_du_tour: list) -> list:
    """Un objet par case de la grille ennemie (ordre de IDS_ENNEMIS), None si vide. Un ennemi sur
    les deux cases d'une colonne (le Boss) n'est publie qu'une fois, sur sa case Avant
    (fusionne=True)."""
    flotte = combat.flotte
    intentions = {id(intention.ennemi): intention for intention in intentions_du_tour}
    # Ennemi de chaque case, detruit compris (ennemi_en ne renvoie que les vivants)
    par_case = {case: ennemi for ennemi in flotte.ennemis for case in flotte.cases_de(ennemi)}
    resultat = {}
    for id_avant, id_arriere in _PAIRES_CASES_ENNEMIES:
        avant = par_case.get(IDS_ENNEMIS[id_avant])
        arriere = par_case.get(IDS_ENNEMIS[id_arriere])
        fusionne = avant is not None and avant is arriere
        resultat[id_avant] = _ennemi_json(avant, id_avant, intentions, fusionne)
        resultat[id_arriere] = None if fusionne else _ennemi_json(arriere, id_arriere, intentions)
    return [resultat[id_case] for id_case in IDS_ENNEMIS]


def _carte_en_main_json(carte: Carte, index: int) -> dict:
    module = combat.vaisseau.module_d_exemplaire(carte.exemplaire_module)
    entree = _carte_json(carte, module.nom if module else None)
    entree["index"] = index
    entree["camp"] = "allie" if carte.cible.camp == Camp.JOUEUR else "ennemi"
    entree["jouable"] = combat.peut_jouer(carte)
    # Cases ou confirmer la carte (specs.md 3.8.2) : decidees par le gameplay, jamais en JS
    entree["cases"] = _ids_cases(combat.cibles_possibles(carte), carte.cible.camp) if entree["jouable"] else []
    return entree


def _nom_source(source) -> tuple[str | None, str | None]:
    """(nom, genre) d'une source d'evenement : carte, ennemi, module, ou None (incendie)."""
    if isinstance(source, Carte):
        return source.nom, "carte"
    if isinstance(source, Ennemi):
        return source.nom, "ennemi"
    if isinstance(source, Module):
        return source.nom, "module"
    return None, None


def _evenement_json(evenement) -> dict:
    """Une entree du journal (des faits, combat.Evenement), mise en phrase par app.js."""
    source_nom, source_genre = _nom_source(evenement.source)
    cible_nom, cible_genre = _nom_source(evenement.cible)
    return {
        "nature": evenement.nature.name,
        "tour": evenement.tour,
        "source_nom": source_nom,
        "source_genre": source_genre,
        "cible_nom": cible_nom,
        "cible_genre": cible_genre,
        "valeur": evenement.valeur,
        "statut": evenement.statut.name if evenement.statut else None,
        "annules_leurre": evenement.annules_leurre,
        "renvoyes": evenement.renvoyes,
        "absorbes_bouclier": evenement.absorbes_bouclier,
        "pv_perdus": evenement.pv_perdus,
        "pv_restants": evenement.pv_restants,
        "dont_surcharge": evenement.dont_surcharge,
        "dont_verrouillage": evenement.dont_verrouillage,
    }


def _etat_dict() -> dict:
    """Etat courant du combat, pour le rendu JS."""
    vaisseau = combat.vaisseau
    deck = combat.deck
    par_id = {_id_case_module(module): module for module in vaisseau.modules}
    # Intentions calculees une fois pour les ennemis et pour les modules vises
    intentions = combat.intentions()
    menaces = _menaces(intentions) if combat.en_cours else {}
    return {
        "etat": combat.etat.name,
        "tour": combat.tour,
        "electricite": combat.electricite,
        "electricite_max": ELECTRICITE_PAR_TOUR,
        "vaisseau": {
            "base": _module_json(vaisseau.principal, "base", menaces),
            "modules": [_module_json(par_id.get(id_case), id_case, menaces) for id_case in IDS_MODULES],
        },
        "ennemis": _ennemis_json(intentions),
        "main": [_carte_en_main_json(carte, index) for index, carte in enumerate(deck.main)],
        "pioche": len(deck.pioche),
        "defausse": len(deck.defausse),
        "epuisees": len(deck.epuisees),
        "hors_service": len(deck.hors_service),
        "journal": [_evenement_json(evenement) for evenement in combat.journal],
    }


# --- Combat : popups (presentation des entrees du journal ajoutees par la derniere action) ---

_SYMBOLES_STATUT = {"BOUCLIER": "🛡", "INCENDIE": "🔥", "RENVOI": "↩", "SURCHARGE": "⚡", "VERROUILLAGE": "🔒"}
# Couleur du popup d'un statut pose ou retire (classes .popup-* de style.css)
_COULEUR_PAR_STATUT = {"BOUCLIER": "bouclier", "INCENDIE": "degats", "RENVOI": "debuff", "SURCHARGE": "surcharge", "VERROUILLAGE": "verrouillage"}


def _popup_evenement(evenement) -> dict | None:
    nature = evenement.nature
    if nature not in (
        NatureEvenement.ATTAQUE, NatureEvenement.RENVOI, NatureEvenement.INCENDIE,
        NatureEvenement.STATUT_POSE, NatureEvenement.STATUT_RETIRE, NatureEvenement.STATUT_FIGE,
        NatureEvenement.REPARATION,
    ) or evenement.cible is None:
        return None
    id_case, camp = _id_case_entite(evenement.cible)
    if id_case is None:
        return None
    if nature == NatureEvenement.STATUT_POSE:
        if evenement.statut == Statut.LEURRE:
            texte = "Leurre"
        else:
            texte = f"+{evenement.valeur} {_SYMBOLES_STATUT[evenement.statut.name]}"
        couleur = _COULEUR_PAR_STATUT.get(evenement.statut.name, "buff")
    elif nature == NatureEvenement.STATUT_FIGE:
        texte = f"{_SYMBOLES_STATUT[evenement.statut.name]} figée"
        couleur = _COULEUR_PAR_STATUT.get(evenement.statut.name, "buff")
    elif nature == NatureEvenement.STATUT_RETIRE:
        # Rien retire (la cible n'avait pas ce statut) : rien a montrer
        if not evenement.valeur:
            return None
        texte = f"-{evenement.valeur} {_SYMBOLES_STATUT[evenement.statut.name]}"
        couleur = _COULEUR_PAR_STATUT.get(evenement.statut.name, "buff")
    elif nature == NatureEvenement.REPARATION:
        if not evenement.valeur:
            # Reparation d'un module deja plein : rien a montrer
            return None
        texte, couleur = f"+{evenement.valeur}", "soin"
    elif not evenement.pv_perdus and (evenement.annules_leurre or evenement.renvoyes or evenement.absorbes_bouclier):
        # Aucun PV perdu : on dit ce qui a arrete l'attaque (leurre, renvoi, bouclier, ou plusieurs)
        morceaux = []
        if evenement.annules_leurre:
            morceaux.append("annulé")
        if evenement.renvoyes:
            morceaux.append(f"↩ {evenement.renvoyes}")
        if evenement.absorbes_bouclier:
            morceaux.append(f"bloqué 🛡{evenement.absorbes_bouclier}")
        texte, couleur = " ".join(morceaux), "debuff" if evenement.renvoyes else "bouclier"
    else:
        texte = f"-{evenement.pv_perdus}"
        if evenement.absorbes_bouclier:
            texte += f" (🛡{evenement.absorbes_bouclier})"
        couleur = "degats"
    return {"id": id_case, "camp": camp, "texte": texte, "couleur": couleur}


def _resultat_combat() -> str:
    """Etat du combat et popups des entrees du journal ajoutees depuis le dernier envoi."""
    global taille_journal_transmise
    nouvelles = combat.journal[taille_journal_transmise:]
    taille_journal_transmise = len(combat.journal)
    popups = [popup for evenement in nouvelles if (popup := _popup_evenement(evenement))]
    return json.dumps({"etat": _etat_dict(), "popups": popups})


def _demarrer_combat(nouveau) -> str:
    global combat, taille_journal_transmise
    combat = nouveau
    taille_journal_transmise = len(combat.journal)
    return json.dumps({"etat": _etat_dict(), "popups": []})


def jouer_carte(index_carte: int, id_case: str) -> str:
    """Joue la carte en main a cet index sur la case touchee (specs.md 3.8)."""
    carte = combat.deck.main[index_carte]
    camp = "allie" if carte.cible.camp == Camp.JOUEUR else "ennemi"
    combat.jouer_carte(carte, _position_case(id_case, camp, carte))
    return _resultat_combat()


def finir_tour() -> str:
    """Termine le tour du joueur : fin de tour, tour ennemi, debut du tour suivant."""
    combat.finir_tour()
    return _resultat_combat()


def etat_deck_combat() -> str:
    """Toutes les cartes du combat en cours, toutes piles confondues (ecran "deck en entier")."""
    noms = {module.exemplaire: module.nom for module in combat.vaisseau.modules}
    return json.dumps(_cartes_regroupees_json(combat.deck.toutes_les_cartes(), noms))


# --- Profils et parties (specs.md 10.3) : la persistance (localStorage) est geree cote JS ;
# ces fonctions ne font que (de)serialiser et appliquer les fonctions de src/gameplay ---


def version_web() -> str:
    return json.dumps(VERSION_WEB)


def _transition_json(partie, ecran) -> str:
    """Partie mise a jour et ecran suivant, decide par src/gameplay/deroulement.py."""
    return json.dumps({"partie": json.loads(partie_vers_json(partie)), "ecran": ecran.name})


def _partie_json(partie) -> dict:
    return json.loads(partie_vers_json(partie))


def creer_profil_web(nom) -> str:
    return profil_vers_json(nouveau_profil(nom))


def lire_partie_web(partie_json) -> str:
    """Partie sauvegardee relue : {"partie": ..., "effacer": bool}. partie vaut None pour une
    ancienne version du jeu, effacer dit si src/web/app.js doit la retirer de localStorage (EN_COURS,
    decision 1, meme regle que partie_en_cours cote PC) ; le profil est garde."""
    partie, effacer = lire_sauvegarde(partie_json)
    return json.dumps({"partie": None if partie is None else _partie_json(partie), "effacer": effacer})


def nouvelle_partie_web() -> str:
    partie = nouvelle_partie()
    return _transition_json(partie, deroulement.ecran_de_reprise(partie))


def infos_vaisseau_web(partie_json) -> str:
    """Modules de la partie par emplacement (accueil, Station, Aventures, survol Vaisseau)."""
    partie = partie_depuis_json(partie_json)
    resultat = {}
    for position, module in partie.vaisseau.items():
        if module is None:
            resultat[position] = None
            continue
        resultat[position] = {
            "module_id": module.id,
            "exemplaire": module.exemplaire,
            "principal": module.principal,
            "pv": module.pv_au_prochain_combat,
            "pv_max": module.pv_max,
            "niveau_maj": module.niveau_maj,
            "nom": module.nom,
            "image": IMAGE_CASE_PRINCIPAL if module.principal else module.image,
            "description": module.description,
        }
    return json.dumps(resultat)


def deck_partie_web(partie_json) -> str:
    """Deck possede d'une partie, regroupe (carte, module) avec quantite."""
    partie = partie_depuis_json(partie_json)
    return json.dumps(_cartes_regroupees_json(deck_de_la_partie(partie), _noms_modules_partie(partie)))


def abandonner_partie_web(partie_json) -> str:
    return partie_vers_json(marquer_terminee(partie_depuis_json(partie_json)))


def choix_module_partie_web(partie_json) -> str:
    """Modules proposes au Niveau 1 (deroulement.candidats_choix_module)."""
    candidats = deroulement.candidats_choix_module(partie_depuis_json(partie_json))
    return json.dumps([
        {"id": candidat.id, "nom": candidat.nom, "image": candidat.image, "description": candidat.description}
        for candidat in candidats
    ])


def choisir_module_partie_web(partie_json, module_id) -> str:
    """Equipe le module choisi et tire les cartes proposees pour lui, deja rattachees au nouvel
    exemplaire. `candidats` vide : src/web/app.js appelle directement resoudre_carte_module_web avec
    None, sans afficher l'ecran (comme le PC)."""
    partie = partie_depuis_json(partie_json)
    modele = charger_modules()[module_id]
    candidats = deroulement.choisir_module(partie, modele, random.Random())
    return json.dumps({
        "partie": _partie_json(partie),
        "module_nom": modele.nom,
        "candidats": [_carte_json(carte, modele.nom) for carte in candidats],
    })


def resoudre_carte_module_web(partie_json, id_carte, exemplaire_module) -> str:
    """Ajoute la carte choisie (id_carte None = Passer) et avance de niveau."""
    partie = partie_depuis_json(partie_json)
    carte = _carte_proposee(id_carte, exemplaire_module) if id_carte is not None else None
    return _transition_json(partie, deroulement.resoudre_carte_module(partie, carte))


def continuer_partie_web(partie_json) -> str:
    """Demarre le combat du niveau courant (deroulement : etape Prime ou Boss)."""
    return _demarrer_combat(combat_depuis_partie(partie_depuis_json(partie_json)))


def _difficulte_json(difficulte) -> dict | None:
    """Difficulte d'une Prime affichee au choix du niveau : tetes de mort et barre."""
    if difficulte is None:
        return None
    return {
        "nombre_ennemis": difficulte.nombre_ennemis,
        "coefficient": float(difficulte.coefficient),
        "remplissage": difficulte.remplissage,
    }


def choix_niveau_web(partie_json) -> str:
    partie = partie_depuis_json(partie_json)
    return json.dumps({
        "niveau": partie.niveau,
        "propositions": [t.name for t in deroulement.propositions_niveau(partie)],
        "difficultes": [_difficulte_json(d) for d in deroulement.difficultes_niveau(partie)],
    })


def choisir_etape_web(partie_json, index) -> str:
    """Proposition `index` choisie : la difficulte d'une Prime est notee dans la partie."""
    partie = partie_depuis_json(partie_json)
    return _transition_json(partie, deroulement.choisir_etape(partie, int(index), random.Random()))


def ecran_reprise_web(partie_json) -> str:
    return json.dumps(deroulement.ecran_de_reprise(partie_depuis_json(partie_json)).name)


def conclure_combat_partie_web(partie_json) -> str:
    """A appeler une seule fois a la fin du combat en cours : PV du principal reportes, Argent et
    candidats de recompense en cas de victoire (deroulement.conclure_combat)."""
    partie = partie_depuis_json(partie_json)
    candidats = deroulement.conclure_combat(partie, combat, random.Random())
    return json.dumps({
        "partie": _partie_json(partie),
        "candidats": [_carte_json(carte, module.nom) for module, carte in candidats if carte is not None],
    })


def recompense_en_attente_web(partie_json) -> str:
    """Cartes de recompense d'un combat gagne, pas encore choisies (reprise d'une partie quittee
    sur l'ecran de recompense) : meme forme que les candidats de conclure_combat_partie_web."""
    partie = partie_depuis_json(partie_json)
    return json.dumps([_carte_json(carte, module.nom) for module, carte in deroulement.recompense_en_attente(partie)])


def resoudre_fin_combat_web(partie_json, victoire, id_carte, exemplaire_module) -> str:
    partie = partie_depuis_json(partie_json)
    carte = _carte_proposee(id_carte, exemplaire_module) if id_carte is not None else None
    return _transition_json(partie, deroulement.resoudre_fin_combat(partie, bool(victoire), carte))


def terminer_victoire_finale_web(partie_json) -> str:
    partie = partie_depuis_json(partie_json)
    return _transition_json(partie, deroulement.terminer_victoire_finale(partie))


def terminer_etape_web(partie_json) -> str:
    """Fin d'une etape hors combat (Station service, Aventures, Planete commerciale)."""
    partie = partie_depuis_json(partie_json)
    return _transition_json(partie, deroulement.terminer_etape(partie))


# --- Station service (specs.md 2.2) : chaque action renvoie {"partie", "succes", "raison"} ; un
# refus (Argent insuffisant, action sans effet) laisse la partie inchangee ---


def constantes_station_service_web() -> str:
    """Valeurs affichees par l'ecran avant toute action (seule source : partie.py)."""
    return json.dumps({"cout": COUT_ACTION_STATION_SERVICE, "pv_reparation": PV_REPARATION, "pv_amelioration": PV_AMELIORATION})


def _resultat_station(partie, resultat) -> str:
    """`raison` : nom du ResultatStation (OK, ARGENT_INSUFFISANT, INUTILE), mis en mots par app.js."""
    return json.dumps({"partie": _partie_json(partie), "succes": bool(resultat), "raison": resultat.name})


def reparer_principal_web(partie_json) -> str:
    """Reparer : toujours le principal (decision 2, refonte-branchement.md)."""
    partie = partie_depuis_json(partie_json)
    return _resultat_station(partie, reparer_principal(partie))


def ameliorer_module_web(partie_json, position) -> str:
    partie = partie_depuis_json(partie_json)
    return _resultat_station(partie, ameliorer_module(partie, position))


def mettre_a_jour_module_web(partie_json, position) -> str:
    partie = partie_depuis_json(partie_json)
    return _resultat_station(partie, mettre_a_jour_module(partie, position))


def deplacer_module_web(partie_json, position_source, position_destination) -> str:
    partie = partie_depuis_json(partie_json)
    return _resultat_station(partie, deplacer_module(partie, position_source, position_destination))


# --- Aventure "Trois lunes" (specs.md 2.5) ---


def constantes_aventure_trois_lunes_web() -> str:
    return json.dumps({"pv_reparation_vaisseau": PV_REPARATION_VAISSEAU, "pv_amelioration": PV_AMELIORATION})


def reparer_vaisseau_aventure_web(partie_json) -> str:
    """Reparer le vaisseau : soigne le principal (decision 3)."""
    partie = partie_depuis_json(partie_json)
    reparer_vaisseau(partie)
    return partie_vers_json(partie)


def ameliorer_module_aventure_web(partie_json, position) -> str:
    partie = partie_depuis_json(partie_json)
    ameliorer_module_aventure(partie, position)
    return partie_vers_json(partie)


def retirer_carte_aventure_web(partie_json, id_carte, exemplaire_module) -> str:
    """Bricoler : retire un exemplaire de cette carte de ce module."""
    partie = partie_depuis_json(partie_json)
    retirer_carte(partie, CartePossedee(id_carte, exemplaire_module))
    return partie_vers_json(partie)


# --- Aventure "Asteroides" (specs.md 2.5) : "Traverser" (deux chocs sur le principal, puis une
# carte offerte ou non) ou "Affronter les pirates" (combat a 3 ennemis) ---


def premier_choc_asteroides_web(partie_json) -> str:
    partie = partie_depuis_json(partie_json)
    subir_degats_principal(partie, DEGATS_ASTEROIDES)
    return partie_vers_json(partie)


def second_choc_asteroides_web(partie_json) -> str:
    """2e choc et carte offerte (ou non), decides en une fois par second_choc_asteroides."""
    partie = partie_depuis_json(partie_json)
    carte = second_choc_asteroides(partie, _modeles_cartes(), random.Random())
    return json.dumps({
        "partie": _partie_json(partie),
        "carte": _carte_json(carte, partie.principal.nom) if carte is not None else None,
    })


def prendre_carte_offerte_asteroides_web(partie_json, id_carte, exemplaire_module) -> str:
    partie = partie_depuis_json(partie_json)
    ajouter_carte(partie, id_carte, exemplaire_module)
    return partie_vers_json(partie)


def combat_aventure_asteroides_web(partie_json) -> str:
    return _demarrer_combat(combat_aventure_asteroides(partie_depuis_json(partie_json)))


# --- Aventure "Police" (specs.md 2.5) : l'etat de resolution est possede par le gameplay
# (EtatAventurePolice), jamais reconstruit cote JS ---


def constantes_aventure_police_web() -> str:
    return json.dumps({"cout_mettre_aux_normes": COUT_METTRE_AUX_NORMES})


def _etat_aventure_police_json(partie) -> dict:
    possedee = etat_aventure_police.carte_actuelle
    carte = _modeles_cartes()[possedee.id].copie(exemplaire_module=possedee.module)
    return {
        "carte": _carte_json(carte, _noms_modules_partie(partie).get(possedee.module)),
        "detourner_disponible": etat_aventure_police.detourner_disponible,
    }


def demarrer_aventure_police_web(partie_json) -> str:
    global etat_aventure_police
    partie = partie_depuis_json(partie_json)
    etat_aventure_police = demarrer_aventure_police(partie, random.Random())
    return json.dumps(_etat_aventure_police_json(partie))


def detourner_police_web(partie_json) -> str:
    partie = partie_depuis_json(partie_json)
    succes = detourner_aventure_police(etat_aventure_police, partie, random.Random())
    resultat = _etat_aventure_police_json(partie)
    resultat["succes"] = succes
    return json.dumps(resultat)


def confiscation_police_web(partie_json) -> str:
    partie = partie_depuis_json(partie_json)
    retirer_carte(partie, etat_aventure_police.carte_actuelle)
    return partie_vers_json(partie)


def mettre_aux_normes_police_web(partie_json) -> str:
    partie = partie_depuis_json(partie_json)
    succes = payer_mise_aux_normes(partie)
    return json.dumps({"partie": _partie_json(partie), "succes": succes})


# --- Outil d'administration : editeur de cartes (specs/outil-editeur-cartes.md) ---
# Aucune regle ici non plus : les listes de choix viennent des enumerations du jeu, la validation
# et l'apercu de Carte.depuis_dict / description_affichee, l'ecriture de cartes_vers_texte_json.

LIBELLES_JOUABLE = {"oui": "Oui", "non": "Non", "supprimee": "Supprimée"}


def est_admin_web(nom) -> str:
    """Le joueur voit-il le bouton Admin (partie.py:est_admin) ?"""
    return json.dumps(est_admin(str(nom)))


def _choix(valeurs, libelles=None) -> list[dict]:
    return [{"valeur": valeur, "libelle": (libelles or {}).get(valeur, valeur)} for valeur in valeurs]


def editeur_reference_web() -> str:
    """Cartes du jeu telles qu'ecrites dans config/cartes.json (entrees brutes, dans l'ordre du
    fichier : la reference a laquelle l'outil compare) et listes de choix des champs."""
    entrees = json.loads(FICHIER_CARTES.read_text(encoding="utf-8"))["cartes"]
    modules = charger_modules()
    images = sorted({entree["image"] for entree in entrees} | {module.image for module in modules.values()} - {""})
    return json.dumps({
        "cartes": entrees,
        "listes": {
            "rarete": _choix([rarete.name.capitalize() for rarete in RareteCarte]),
            "categorie": _choix([categorie.value for categorie in CategorieCarte]),
            "cible": _choix([cible.value for cible in CibleCarte]),
            "jouable": _choix([jouabilite.value for jouabilite in Jouabilite], LIBELLES_JOUABLE),
            "modules": [{"valeur": module.id, "libelle": module.nom} for module in modules.values()],
            "images": _choix([image for image in images if image.startswith("assets/cartes/")]),
        },
    }, ensure_ascii=False)


def _effets_de_controle(entree: dict) -> list[dict]:
    """Effets provisoires pour verifier une carte sans ses effets, qui ne se saisissent pas dans
    l'outil (decision utilisateur : ils se deduisent de la description et sont ecrits par l'agent a
    l'integration) : un effet neutre par valeur nommee, pour que chaque valeur "serve"."""
    valeurs = entree.get("valeurs") if isinstance(entree.get("valeurs"), dict) else {}
    if valeurs:
        return [{"nature": "DEGATS", "valeur": nom} for nom in valeurs]
    return [{"nature": "ANNULATION_PROCHAINE_ATTAQUE"}]


def editeur_valider_web(json_entrees) -> str:
    """Verifie chaque carte comme au chargement de config/cartes.json (Carte.depuis_dict, modules
    connus, id unique), SAUF ses effets, verifies a part : des effets qui ne correspondent plus aux
    valeurs ne bloquent pas l'outil, ils sont a ecrire par l'agent (effets_a_revoir). Renvoie, dans
    le meme ordre, {"erreurs": [...], "apercu": texte ou None, "effets_a_revoir": bool}."""
    entrees = json.loads(json_entrees)
    ids_modules = charger_modules().keys()
    comptes = {}
    for entree in entrees:
        comptes[entree.get("id")] = comptes.get(entree.get("id"), 0) + 1
    resultats = []
    for entree in entrees:
        erreurs, apercu = [], None
        if not str(entree.get("id") or "").strip():
            erreurs.append("Id manquant")
        elif comptes[entree.get("id")] > 1:
            erreurs.append(f"Id {entree.get('id')} utilisé par plusieurs cartes")
        try:
            carte = Carte.depuis_dict(dict(entree, effets=_effets_de_controle(entree)))
            verifier_modules_de_la_carte(carte, ids_modules)
            apercu = carte.description_affichee()
        except (ValueError, TypeError, KeyError, AttributeError, IndexError) as erreur:
            erreurs.append(str(erreur))
        effets_a_revoir = False
        if not erreurs:
            try:
                Carte.depuis_dict(entree)
            except (ValueError, TypeError, KeyError, AttributeError, IndexError):
                effets_a_revoir = True
        resultats.append({"erreurs": erreurs, "apercu": apercu, "effets_a_revoir": effets_a_revoir})
    return json.dumps(resultats, ensure_ascii=False)


def editeur_exporter_web(json_entrees) -> str:
    """Ces cartes (les modifiees ou ajoutees, choisies par l'editeur) au format et dans la mise en
    forme de config/cartes.json, a fusionner par id dans le fichier a l'integration."""
    return json.dumps(cartes_vers_texte_json(json.loads(json_entrees)), ensure_ascii=False)

