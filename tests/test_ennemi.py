"""
Tests unitaires pour src/gameplay/ennemi.py (Ennemi, ennemi de la refonte) et
config/ennemis.json.
"""

import json
from fractions import Fraction

from pathlib import Path

import pytest

from src.gameplay.ennemi import (
    FICHIER_ENNEMIS, CibleEffetEnnemi, EffetEnnemi, Ennemi, NatureEffetEnnemi, ValeurEnnemi,
    charger_ennemis,
)
from src.gameplay.statut import Statut

# Ennemis figes pour les tests de mecanique (pas les valeurs reglables de config/ennemis.json)
ENNEMIS_MECANIQUE = Path(__file__).parent / "donnees" / "ennemis_mecanique.json"


def _entree(id_ennemi: str) -> dict:
    """Entree brute d'un ennemi dans config/ennemis.json (pour fabriquer des variantes)."""
    entrees = json.loads(FICHIER_ENNEMIS.read_text(encoding="utf-8"))["ennemis"]
    return json.loads(json.dumps(next(entree for entree in entrees if entree["id"] == id_ennemi)))


def _en_combat(id_ennemi: str, coefficient=1) -> Ennemi:
    return charger_ennemis(ENNEMIS_MECANIQUE)[id_ennemi].pour_combat(coefficient)


# --- config/ennemis.json ---


def test_les_ennemis_actuels_sont_dans_le_json():
    ennemis = charger_ennemis()

    assert sorted(ennemis) == sorted([
        "ENM_PAT_LE_PIRATE", "ENM_LE_NETTOYEUR", "ENM_PETIT_JEAN", "ENM_LE_PUZZLE", "ENM_MIROIR", "ENM_BOSS_PIRATES",
        # Nouveaux ennemis du 2026-11-28 (specs/refonte-ennemis.md)
        "ENM_LA_MECHE", "ENM_LE_GROS_CANON", "ENM_LE_TIREUR_D_ELITE", "ENM_LE_SABOTEUR", "ENM_L_INCENDIAIRE",
        "ENM_LE_MECANO",
    ])
    assert all(Path(FICHIER_ENNEMIS.parents[1] / ennemi.image).exists() for ennemi in ennemis.values())
    assert ennemis["ENM_BOSS_PIRATES"].emplacements == 2


# --- Valeurs : augmentation et coefficient (specs.md 13.1.3, 13.1.4) ---


def test_exemple_de_la_spec_6_plus_1_tous_les_2_tours_coefficient_1_5():
    valeur = ValeurEnnemi(base=6, augmentation=1, tous_les=2)

    assert [valeur.au_tour(tour, Fraction("1.5")) for tour in range(1, 6)] == [9, 9, 10, 10, 12]


def test_une_augmentation_tous_les_tours_suit_la_formule_de_l_utilisateur():
    valeur = ValeurEnnemi(base=5, augmentation=2)

    assert [valeur.au_tour(tour) for tour in range(1, 5)] == [5, 7, 9, 11]


def test_le_coefficient_s_applique_aux_pv_et_aux_valeurs_arrondi_a_l_inferieur():
    boss = _en_combat("ENM_BOSS_PIRATES", 1.5)

    assert (boss.pv_max, boss.pv) == (225, 225)
    assert boss.valeurs_au_tour(1) == {"degats": 7, "bouclier": 15}


def test_le_coefficient_ne_souffre_pas_des_erreurs_d_arrondi_des_flottants():
    # 1.15 x 20 vaut 22.999999999999996 en flottants
    assert ValeurEnnemi(base=20).au_tour(1, Fraction("1.15")) == 23


def test_un_coefficient_inferieur_a_1_est_refuse():
    with pytest.raises(ValueError, match="au moins 1"):
        _en_combat("ENM_PAT_LE_PIRATE", 0.9)


def test_les_valeurs_montent_au_fil_des_tours():
    pat = _en_combat("ENM_PAT_LE_PIRATE")

    assert [pat.valeur("degats", tour) for tour in range(1, 7)] == [5, 5, 5, 6, 6, 6]


def test_le_modele_n_est_jamais_modifie_par_le_combat():
    modele = charger_ennemis(ENNEMIS_MECANIQUE)["ENM_PETIT_JEAN"]
    combat = modele.pour_combat(2)
    combat.subir_degats(30)
    combat.statuts.ajouter(Statut.BOUCLIER, 6)
    combat.avancer_cycle()

    assert (modele.pv, modele.etape, modele.coefficient, modele.statuts.intensites) == (None, 0, 1, {})


# --- Cycle d'actions ---


def test_le_cycle_revient_a_la_premiere_etape():
    boss = _en_combat("ENM_BOSS_PIRATES")
    natures = []
    for _ in range(4):
        natures.append([effet.nature for effet in boss.etape_courante])
        boss.avancer_cycle()

    attaque, bouclier = NatureEffetEnnemi.ATTAQUE, NatureEffetEnnemi.BOUCLIER
    assert natures == [[attaque], [attaque], [attaque, bouclier], [attaque]]


def test_bouclier_et_renvoi_posent_le_statut_du_meme_nom():
    assert NatureEffetEnnemi.BOUCLIER.statut_pose == Statut.BOUCLIER
    assert NatureEffetEnnemi.RENVOI.statut_pose == Statut.RENVOI
    assert NatureEffetEnnemi.ATTAQUE.statut_pose is None


def test_le_nettoyeur_attaque_deux_fois():
    (effet,) = _en_combat("ENM_LE_NETTOYEUR").etape_courante

    assert (effet.nature, effet.repetitions) == (NatureEffetEnnemi.ATTAQUE, 2)


# --- Combat ---


def test_le_bouclier_absorbe_puis_baisse_de_un_a_la_fin_du_tour_du_joueur():
    jean = _en_combat("ENM_PETIT_JEAN")
    jean.statuts.ajouter(Statut.BOUCLIER, 6)

    jean.subir_degats(4)
    jean.fin_du_tour_du_joueur()

    assert (jean.pv, jean.statuts[Statut.BOUCLIER]) == (100, 1)


def test_l_incendie_frappe_avant_la_baisse_du_bouclier_et_baisse_de_un():
    pat = _en_combat("ENM_PAT_LE_PIRATE")
    pat.statuts.ajouter(Statut.BOUCLIER, 3)
    pat.statuts.ajouter(Statut.INCENDIE, 4)

    pat.fin_du_tour_du_joueur()
    assert (pat.pv, pat.statuts[Statut.BOUCLIER], pat.statuts[Statut.INCENDIE]) == (49, 0, 3)

    pat.fin_du_tour_du_joueur()
    assert (pat.pv, pat.statuts[Statut.INCENDIE]) == (46, 2)


def test_le_renvoi_renvoie_jusqu_a_sa_valeur_et_le_protege_encaisse_le_reste():
    pat = _en_combat("ENM_PAT_LE_PIRATE")
    pat.statuts.ajouter(Statut.RENVOI, 5)

    assert pat.subir_degats(3).renvoyes == 3 and pat.pv == 50
    assert pat.subir_degats(6).renvoyes == 2 and pat.pv == 46
    assert pat.subir_degats(4).renvoyes == 0 and pat.pv == 42


def test_les_renvois_s_additionnent_et_baissent_de_un_par_tour():
    pat = _en_combat("ENM_PAT_LE_PIRATE")
    pat.statuts.ajouter(Statut.RENVOI, 5)
    pat.statuts.ajouter(Statut.RENVOI, 5)
    assert pat.statuts[Statut.RENVOI] == 10

    pat.fin_du_tour_du_joueur()
    assert pat.statuts[Statut.RENVOI] == 9
    assert pat.subir_degats(6).renvoyes == 6 and pat.pv == 50


def test_l_ennemi_est_detruit_a_zero_pv():
    nettoyeur = _en_combat("ENM_LE_NETTOYEUR")

    nettoyeur.subir_degats(40)

    assert nettoyeur.pv == 0 and nettoyeur.est_detruit()


# --- Lecture du JSON ---


def test_une_cle_inconnue_est_refusee():
    entree = _entree("ENM_PAT_LE_PIRATE")
    entree["points_de_vie"] = 50

    with pytest.raises(ValueError, match="^Ennemi ENM_PAT_LE_PIRATE : cles inconnues"):
        Ennemi.depuis_dict(entree)


def test_une_valeur_citee_par_un_effet_doit_exister():
    entree = _entree("ENM_PAT_LE_PIRATE")
    entree["actions"][0][0]["valeur"] = "degat"

    with pytest.raises(ValueError, match="^Ennemi ENM_PAT_LE_PIRATE : valeur inconnue 'degat'"):
        Ennemi.depuis_dict(entree)


def test_une_erreur_dans_une_valeur_est_signalee_avec_l_id_de_l_ennemi():
    entree = _entree("ENM_PAT_LE_PIRATE")
    entree["valeurs"]["degats"]["tous_les"] = 0

    with pytest.raises(ValueError, match="^Ennemi ENM_PAT_LE_PIRATE : tous_les"):
        Ennemi.depuis_dict(entree)


def test_une_etape_vide_est_acceptee_l_ennemi_se_prepare():
    """Le Gros Canon (decision utilisateur du 2026-11-28) : une etape sans effet."""
    entree = _entree("ENM_PAT_LE_PIRATE")
    entree["actions"].append([])

    assert Ennemi.depuis_dict(entree).actions[1] == ()


def test_un_cycle_sans_etape_est_refuse():
    entree = _entree("ENM_PAT_LE_PIRATE")
    entree["actions"] = []

    with pytest.raises(ValueError, match="au moins une etape"):
        Ennemi.depuis_dict(entree)


@pytest.mark.parametrize("nature, cible", [
    (NatureEffetEnnemi.ATTAQUE, CibleEffetEnnemi.SOI_MEME),
    (NatureEffetEnnemi.BOUCLIER, CibleEffetEnnemi.PROXIMITE),
])
def test_une_cible_du_mauvais_camp_est_refusee(nature, cible):
    with pytest.raises(ValueError, match="ne peut pas viser"):
        EffetEnnemi(nature, "degats", cible)


# --- Corrections de la review de la PR #60 ---


def test_un_tour_inferieur_a_1_est_refuse():
    with pytest.raises(ValueError, match="tour doit valoir au moins 1"):
        ValeurEnnemi(base=5, augmentation=2).au_tour(0)


def test_une_valeur_qui_n_est_pas_un_objet_est_signalee_avec_l_id_de_l_ennemi():
    entree = _entree("ENM_PAT_LE_PIRATE")
    entree["valeurs"]["degats"] = 5

    with pytest.raises(ValueError, match="^Ennemi ENM_PAT_LE_PIRATE, valeur 'degats' : objet attendu"):
        Ennemi.depuis_dict(entree)


def test_un_id_d_ennemi_en_double_est_refuse(tmp_path):
    fichier = tmp_path / "ennemis.json"
    entrees = [_entree("ENM_PAT_LE_PIRATE"), _entree("ENM_PAT_LE_PIRATE")]
    fichier.write_text(json.dumps({"ennemis": entrees}), encoding="utf-8")

    with pytest.raises(ValueError, match="ENM_PAT_LE_PIRATE en double"):
        charger_ennemis(fichier)


def test_les_methodes_de_combat_refusent_un_ennemi_hors_combat():
    with pytest.raises(ValueError, match="hors combat"):
        charger_ennemis()["ENM_PAT_LE_PIRATE"].subir_degats(5)
