"""
Essai cible (demande utilisateur, 2026-11-28) : decks construits autour de la Surcharge ou du
Verrouillage, avec ou sans Feu a volonte, compares a un deck temoin de missiles simples. Meme
nombre de cartes ajoutees au deck de depart (6, +1 pour Feu a volonte), memes flottes et memes
graines pour tous les decks, bot de recherche. La campagne de reference du 2026-11-28 tirait ses
cartes au hasard : ces combos n'y etaient presque jamais reunis.

    python -m outils.simulation.essai_combos --graines 20
"""

import argparse
import os
import random
import statistics
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

from outils.simulation.bot import BotRecherche, jouer_combat
from outils.simulation.combats import construire_combat, flottes_testees
from src.gameplay.carte import charger_cartes
from src.gameplay.combat import NatureEvenement
from src.gameplay.statut import Statut

FEU_A_VOLONTE = "CRT_78"
# Missiles du Lanceur sans Surcharge ni Verrouillage : Missile guide, Missiles jumeaux, Ogive lourde,
# Missile thermique, Torpille avant, Missile de couverture
TEMOIN = ["CRT_53", "CRT_58", "CRT_15", "CRT_65", "CRT_81", "CRT_54"]
# Reacteur en surtension, Post-combustion, Armer le lanceur, Amplificateur, Lanceur incandescent,
# Missile surcharge
SURCHARGE = ["CRT_95", "CRT_51", "CRT_72", "CRT_68", "CRT_77", "CRT_75"]
# Missile marqueur, Ogive de marquage, Missile verrouilleur, Missile de precision, Laser de visee,
# Protocole de ciblage
VERROUILLAGE = ["CRT_56", "CRT_57", "CRT_73", "CRT_74", "CRT_85", "CRT_106"]
DECKS = {
    "Témoin": TEMOIN,
    "Témoin + Feu à volonté": TEMOIN + [FEU_A_VOLONTE],
    "Surcharge": SURCHARGE,
    "Surcharge + Feu à volonté": SURCHARGE + [FEU_A_VOLONTE],
    "Verrouillage": VERROUILLAGE,
    "Verrouillage + Feu à volonté": VERROUILLAGE + [FEU_A_VOLONTE],
}


class MesureStatuts:
    """Plus forte Surcharge du principal et plus fort Verrouillage d'un ennemi, apres chaque action."""

    def __init__(self):
        self.surcharge = 0
        self.verrouillage = 0

    def apres_action(self, combat) -> None:
        self.surcharge = max(self.surcharge, combat.vaisseau.principal.statuts[Statut.SURCHARGE])
        for ennemi in combat.flotte.ennemis_vivants():
            self.verrouillage = max(self.verrouillage, ennemi.statuts[Statut.VERROUILLAGE])

    def avant_fin_de_tour(self, combat) -> None:
        self.apres_action(combat)


def jouer(nom_deck: str, flotte: tuple[str, ...], graine: int) -> dict:
    combat = construire_combat("impose", flotte, graine, cartes_imposees=DECKS[nom_deck])
    mesure = MesureStatuts()
    stats = jouer_combat(combat, BotRecherche(random.Random(graine)), mesure)
    attaques = [
        e for e in combat.journal
        if e.nature == NatureEvenement.ATTAQUE and e.cible in combat.flotte.ennemis
    ]
    stats.update(
        deck=nom_deck, flotte=list(flotte), surcharge_max=mesure.surcharge, verrouillage_max=mesure.verrouillage,
        degats_surcharge=sum(e.dont_surcharge or 0 for e in attaques),
        degats_verrouillage=sum(e.dont_verrouillage or 0 for e in attaques),
        plus_gros_coup=max((e.valeur for e in attaques), default=0),
    )
    return stats


def _jouer(tache):
    return jouer(*tache)


def _ligne(nom: str, groupe: list[dict]) -> str:
    moy = statistics.mean
    return (
        f"| {nom} | {len(groupe)} | {100 * moy(r['victoire'] for r in groupe):.0f} % | "
        f"{moy(r['pv_principal_perdus'] for r in groupe):.1f} | {moy(r['tours'] for r in groupe):.1f} | "
        f"{moy(r['surcharge_max'] for r in groupe):.1f} / {max(r['surcharge_max'] for r in groupe)} | "
        f"{moy(r['verrouillage_max'] for r in groupe):.1f} / {max(r['verrouillage_max'] for r in groupe)} | "
        f"{moy(r['degats_surcharge'] for r in groupe):.1f} | {moy(r['degats_verrouillage'] for r in groupe):.1f} | "
        f"{moy(r['plus_gros_coup'] for r in groupe):.1f} / {max(r['plus_gros_coup'] for r in groupe)} |"
    )


ENTETE = (
    "| Deck | Combats | Victoires | PV principal perdus | Tours | Surcharge max (moy. / max) | "
    "Verrouillage max (moy. / max) | Dégâts dus à la Surcharge / combat | Dégâts dus au Verrouillage / combat | "
    "Plus gros coup (moy. / max) |\n|---|---|---|---|---|---|---|---|---|---|"
)


def main() -> None:
    options = argparse.ArgumentParser(description=__doc__)
    options.add_argument("--graines", type=int, default=20)
    options.add_argument("--graine", type=int, default=1)
    arguments = options.parse_args()
    flottes = flottes_testees()
    taches = [(d, f, arguments.graine + k) for d in DECKS for f in flottes for k in range(arguments.graines)]
    debut = time.time()
    with ProcessPoolExecutor(max_workers=os.cpu_count()) as executeur:
        resultats = list(executeur.map(_jouer, taches, chunksize=4))

    print("## Tous les combats\n")
    print(ENTETE)
    for nom in DECKS:
        print(_ligne(nom, [r for r in resultats if r["deck"] == nom]))
    dures = [f for f in flottes if len(f) == 2 and "ENM_LE_NETTOYEUR" in f] + [f for f in flottes if f == ("ENM_BOSS_PIRATES",)]
    print("\n## Flottes dures (paires avec Le nettoyeur, Boss)\n")
    print(ENTETE)
    for nom in DECKS:
        print(_ligne(nom, [r for r in resultats if r["deck"] == nom and tuple(r["flotte"]) in dures]))
    print("\n## Boss\n")
    print(ENTETE)
    for nom in DECKS:
        print(_ligne(nom, [r for r in resultats if r["deck"] == nom and r["flotte"] == ["ENM_BOSS_PIRATES"]]))

    print("\n## Cartes ajoutées : jouées / vues en main\n")
    print("| Deck | Cartes (jouées / vues en main) |\n|---|---|")
    noms_cartes = {id_carte: carte.nom for id_carte, carte in charger_cartes().items()}
    for nom, ids in DECKS.items():
        jouees, vues = Counter(), Counter()
        for r in resultats:
            if r["deck"] == nom:
                jouees.update(r["cartes_jouees"])
                vues.update(r["cartes_vues"])
        detail = ", ".join(f"{noms_cartes[i]} {100 * jouees[i] / max(1, vues[i]):.0f} %" for i in ids)
        print(f"| {nom} | {detail} |")
    print(f"\n{len(resultats)} combats en {time.time() - debut:.0f} s.")


if __name__ == "__main__":
    main()
