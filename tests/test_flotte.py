"""
Tests unitaires pour src/gameplay/flotte.py (ennemis de la refonte sur la grille ennemie).
"""

import random
from fractions import Fraction

import pytest

from src.gameplay.ennemi import charger_ennemis
from src.gameplay.flotte import (
    COEFFICIENTS_DEBUT,
    COEFFICIENTS_SUITE,
    ID_BOSS,
    NOMBRE_ENNEMIS_ASTEROIDES,
    NOMBRES_ENNEMIS_DEBUT,
    NOMBRES_ENNEMIS_SUITE,
    DifficultePrime,
    Flotte,
    flotte_asteroides,
    flotte_boss,
    flotte_prime,
    placer_ennemis,
    tirer_difficulte_prime,
    tirer_difficultes_primes,
)
from src.gameplay.position import Ligne, Position, Colonne


def _ennemi(id_ennemi):
    return charger_ennemis()[id_ennemi].pour_combat()


def test_ordre_de_jeu_avant_puis_arriere_de_droite_a_gauche():
    """Decision utilisateur : la colonne gauche est en bas de l'ecran."""
    arriere_droite, avant_gauche, avant_droite = (_ennemi("ENM_PAT_LE_PIRATE") for _ in range(3))
    flotte = Flotte({
        Position(Ligne.ARRIERE, Colonne.DROITE): arriere_droite,
        Position(Ligne.AVANT, Colonne.GAUCHE): avant_gauche,
        Position(Ligne.AVANT, Colonne.DROITE): avant_droite,
    })

    assert flotte.ennemis_vivants() == [avant_droite, avant_gauche, arriere_droite]


def test_un_ennemi_sur_deux_cases_compte_une_fois_et_est_dans_les_deux_lignes():
    boss = _ennemi("ENM_BOSS_PIRATES")
    flotte = Flotte({Position(Ligne.AVANT, Colonne.MID): boss, Position(Ligne.ARRIERE, Colonne.MID): boss})

    assert flotte.ennemis_vivants() == [boss]
    assert flotte.ennemis_vivants_de_ligne(Ligne.ARRIERE) == [boss]
    assert flotte.colonne_de(boss) == Colonne.MID


def test_le_nombre_de_cases_doit_correspondre_aux_emplacements():
    with pytest.raises(ValueError, match="1 case"):
        Flotte({Position(Ligne.AVANT, Colonne.MID): _ennemi("ENM_BOSS_PIRATES")})


def test_la_flotte_est_vide_quand_tous_les_ennemis_sont_detruits():
    pat = _ennemi("ENM_PAT_LE_PIRATE")
    flotte = Flotte({Position(Ligne.AVANT, Colonne.MID): pat})

    pat.subir_degats(50)

    assert flotte.est_vide() and flotte.ennemi_en(Position(Ligne.AVANT, Colonne.MID)) is None


def test_les_cases_d_un_ennemi_absent_de_la_flotte_sont_refusees():
    flotte = Flotte({Position(Ligne.AVANT, Colonne.MID): _ennemi("ENM_PAT_LE_PIRATE")})

    with pytest.raises(ValueError, match="absent de cette flotte"):
        flotte.cases_de(_ennemi("ENM_PAT_LE_PIRATE"))


# --- Composition des flottes du parcours (refonte-branchement.md 2, decision 4) ---


def _lignes(flotte: Flotte, id_ennemi: str) -> list[Ligne]:
    return [flotte.cases_de(e)[0].ligne for e in flotte.ennemis if e.id == id_ennemi]


def test_difficulte_prime_1_ou_2_ennemis_jusqu_a_x2_au_niveau_5_puis_1_a_3_jusqu_a_x3():
    """Decisions utilisateur du 2026-11-28 (specs/refonte-ennemis.md) : coefficients ronds."""
    debut = {tirer_difficulte_prime(5, random.Random(graine)) for graine in range(200)}
    suite = {tirer_difficulte_prime(6, random.Random(graine)) for graine in range(200)}

    assert {d.nombre_ennemis for d in debut} == set(NOMBRES_ENNEMIS_DEBUT) == {1, 2}
    assert {d.coefficient for d in debut} == set(COEFFICIENTS_DEBUT) == {1, Fraction(3, 2), 2}
    assert {d.nombre_ennemis for d in suite} == set(NOMBRES_ENNEMIS_SUITE) == {1, 2, 3}
    assert {d.coefficient for d in suite} == set(COEFFICIENTS_SUITE) == {1, Fraction(3, 2), 2, Fraction(5, 2), 3}
    assert all((d.coefficient * 2).denominator == 1 for d in debut | suite)


def test_parmi_les_primes_d_un_niveau_il_y_en_a_toujours_une_a_x1():
    """Decision utilisateur (2026-11-28) : le joueur a toujours un combat facile possible."""
    for graine in range(100):
        for niveau, nombre in ((3, 1), (3, 3), (7, 1), (7, 2), (7, 3)):
            primes = tirer_difficultes_primes(niveau, nombre, random.Random(graine))
            assert len(primes) == nombre == len(set(primes))
            assert any(prime.coefficient == 1 for prime in primes)


def test_barre_de_difficulte_vide_a_x1_pleine_a_x5():
    assert DifficultePrime(1, Fraction(1)).remplissage == 0
    assert DifficultePrime(1, Fraction(3)).remplissage == 0.5
    assert DifficultePrime(1, Fraction(5)).remplissage == 1


def test_placer_ennemis_protecteurs_a_l_avant_proteges_a_l_arriere():
    for graine in range(10):
        flotte = placer_ennemis([_ennemi("ENM_LE_NETTOYEUR"), _ennemi("ENM_PETIT_JEAN"), _ennemi("ENM_PAT_LE_PIRATE")], random.Random(graine))

        assert _lignes(flotte, "ENM_PETIT_JEAN") == [Ligne.AVANT]
        assert _lignes(flotte, "ENM_LE_NETTOYEUR") == [Ligne.ARRIERE]
        # Les autres d'abord a l'avant
        assert _lignes(flotte, "ENM_PAT_LE_PIRATE") == [Ligne.AVANT]


def test_placer_ennemis_un_4e_protecteur_passe_a_l_arriere():
    flotte = placer_ennemis([_ennemi("ENM_PETIT_JEAN") for _ in range(4)], random.Random(1))

    assert sorted(_lignes(flotte, "ENM_PETIT_JEAN"), key=lambda c: c.value) == [Ligne.AVANT] * 3 + [Ligne.ARRIERE]


def test_placer_ennemis_un_4e_protege_passe_a_l_avant():
    flotte = placer_ennemis([_ennemi("ENM_LE_NETTOYEUR") for _ in range(4)], random.Random(1))

    assert sorted(_lignes(flotte, "ENM_LE_NETTOYEUR"), key=lambda c: c.value) == [Ligne.AVANT] + [Ligne.ARRIERE] * 3


def test_placer_ennemis_refuse_plus_de_6_ennemis_ou_un_ennemi_de_deux_cases():
    with pytest.raises(ValueError, match="7 ennemis"):
        placer_ennemis([_ennemi("ENM_PAT_LE_PIRATE") for _ in range(7)], random.Random(1))
    with pytest.raises(ValueError, match="une case"):
        placer_ennemis([_ennemi(ID_BOSS)], random.Random(1))


def test_flotte_prime_selon_sa_difficulte_sans_le_boss():
    modeles = charger_ennemis()
    for graine in range(10):
        for nombre, coefficient in ((1, Fraction(1)), (3, Fraction(5, 2))):
            flotte = flotte_prime(modeles, DifficultePrime(nombre, coefficient), random.Random(graine))
            assert len(flotte.ennemis) == nombre
            assert all(ennemi.id != ID_BOSS and ennemi.coefficient == coefficient for ennemi in flotte.ennemis)


def test_flotte_asteroides_a_3_ennemis():
    assert len(flotte_asteroides(charger_ennemis(), random.Random(1)).ennemis) == NOMBRE_ENNEMIS_ASTEROIDES == 3


def test_flotte_boss_sur_les_deux_cases_du_milieu():
    flotte = flotte_boss(charger_ennemis())

    (boss,) = flotte.ennemis
    assert boss.id == ID_BOSS
    assert flotte.cases_de(boss) == [Position(Ligne.AVANT, Colonne.MID), Position(Ligne.ARRIERE, Colonne.MID)]
