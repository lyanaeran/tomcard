# Essai ciblé — decks Surcharge et Verrouillage, avec ou sans Feu à volonté — 28 novembre 2026

*Demande de l'utilisateur après la campagne de référence du même jour
(`analyse_2026-11-28_reference.md`) : dans un deck tiré au hasard, les combos de Surcharge et de
Verrouillage ne sont presque jamais réunis. Ici, on les impose. Valeurs des cartes actuelles, avant
réglage.*

## État du jeu testé

| | |
|---|---|
| **Code** | branche `devjeux` (après la PR #83), nouvel essai `outils/simulation/essai_combos.py` ; `construire_combat` accepte des cartes imposées. Aucune règle de jeu modifiée |
| **Decks** | Deck de départ (Laser ×4, Bouclier ×4, Protéger le vaisseau, Réparation) + 6 cartes imposées, et la même chose + Feu à volonté. **Témoin** : Missile guidé, Missiles jumeaux, Ogive lourde, Missile thermique, Torpille avant, Missile de couverture. **Surcharge** : Réacteur en surtension, Post-combustion, Armer le lanceur, Amplificateur, Lanceur incandescent, Missile surchargé. **Verrouillage** : Missile marqueur, Ogive de marquage, Missile verrouilleur, Missile de précision, Laser de visée, Protocole de ciblage |
| **Combats** | 6 decks × 21 flottes (5 ennemis seuls, 15 paires, Boss) × 20 graines = **2 520 combats**, mêmes flottes et mêmes graines pour tous les decks, bot de recherche |
| **Durée** | 37 min sur 20 cœurs : quelques combats du deck Surcharge sont très longs pour le bot (beaucoup de copies du combat à examiner) |
| **Reproduire** | `python -m outils.simulation.essai_combos --graines 20` ; tableaux bruts dans `outils/simulation/resultats/2026-11-28_essai_combos.md` (non versionné) |

**Limite importante** : le bot ne voit que le tour suivant. Il estime la Surcharge à venir avec une
règle simple, mais **il ne prépare pas un combo sur plusieurs tours** (poser de la Surcharge, la
garder, puis la multiplier). Un joueur humain jouera probablement mieux le deck Surcharge.

---

## En bref

1. **Le deck Verrouillage est le plus fort** : 100 % de victoires partout, le moins de PV perdus
   (10,1 en moyenne, **9,7 contre le Boss** au lieu de 37,5 pour le témoin), les combats les plus
   courts. Le Verrouillage apporte environ 48 dégâts par combat, 87 contre le Boss.
2. **Le deck Surcharge est moins bon que le témoin** pour le bot : 95 % de victoires au lieu de
   100 %, des combats plus longs (9,9 tours au lieu de 6,4), et seulement **80 % contre le Boss**.
   Les cartes de préparation ne font pas de dégâts tout de suite, et le bot les joue mal (environ
   40 à 50 % des fois).
3. **Mais la Surcharge peut exploser** : jusqu'à **Surcharge 64** sans Feu à volonté, **268** avec,
   et un coup à **518 dégâts** (le Boss a quelques dizaines de PV). C'est rare et tardif : en
   moyenne la Surcharge plafonne à 15 (36 avec Feu à volonté).
4. **Feu à volonté est fort dans un deck de missiles simples** : contre le Boss, le témoin perd
   37,5 PV sans lui et **14,8 avec**, et finit en 8,6 tours au lieu de 12,2. Il est joué presque à
   chaque fois qu'il est en main (97 %).
5. **Feu à volonté n'aide pas les combos tels que le bot les joue** : avec la Surcharge, les
   victoires baissent sur les flottes dures (91 % → 81 %) et contre le Boss (80 % → 65 %) ; avec le
   Verrouillage, rien ne change. Il coûte 2 électricité un tour où le deck combo a déjà besoin de
   préparer.

---

## 1. Tous les combats (420 par deck)

| Deck | Victoires | PV du principal perdus | Tours | Surcharge max (moy. / max) | Verrouillage max (moy. / max) | Dégâts dus à la Surcharge / combat | Dégâts dus au Verrouillage / combat | Plus gros coup (moy. / max) |
|---|---|---|---|---|---|---|---|---|
| Témoin | 100 % | 11,5 | 6,4 | – | – | – | – | 8,7 / 9 |
| Témoin + Feu à volonté | 100 % | 10,3 | 4,9 | – | – | – | – | 8,6 / 9 |
| Surcharge | 95 % | 11,5 | 9,9 | 15,2 / 64 | – | 65,3 | – | 28,5 / 118 |
| Surcharge + Feu à volonté | 95 % | 16,0 | 7,8 | 36,1 / **268** | – | 82,2 | – | 52,9 / **518** |
| Verrouillage | 100 % | 10,1 | 4,9 | – | 9,4 / 19 | – | 48,3 | 30,9 / 80 |
| Verrouillage + Feu à volonté | 100 % | 12,2 | 4,6 | – | 11,4 / 26 | – | 52,7 | 27,3 / 88 |

## 2. Flottes dures (paires avec Le nettoyeur, et le Boss : 120 combats par deck)

| Deck | Victoires | PV perdus | Tours |
|---|---|---|---|
| Témoin | 100 % | 25,2 | 6,5 |
| Témoin + Feu à volonté | 100 % | 20,8 | 5,4 |
| Surcharge | 91 % | 22,3 | 8,7 |
| Surcharge + Feu à volonté | **81 %** | **32,7** | 7,6 |
| Verrouillage | 100 % | **16,9** | 4,8 |
| Verrouillage + Feu à volonté | 99 % | 20,9 | 4,6 |

## 3. Boss (20 combats par deck)

| Deck | Victoires | PV perdus | Tours |
|---|---|---|---|
| Témoin | 100 % | 37,5 | 12,2 |
| Témoin + Feu à volonté | 100 % | **14,8** | 8,6 |
| Surcharge | 80 % | 20,7 | 12,2 |
| Surcharge + Feu à volonté | **65 %** | 32,1 | 12,9 |
| Verrouillage | 100 % | **9,7** | 7,3 |
| Verrouillage + Feu à volonté | 100 % | 14,1 | 7,2 |

## 4. Cartes ajoutées : jouées quand elles sont en main

| Deck | Cartes |
|---|---|
| Témoin | 89 à 104 % |
| Surcharge | Réacteur en surtension 46 %, Post-combustion 45 %, Armer le lanceur 51 %, Amplificateur 41 %, Lanceur incandescent 37 %, Missile surchargé 42 % |
| Surcharge + Feu à volonté | les mêmes entre 27 et 54 %, Feu à volonté 103 % |
| Verrouillage | 66 à 84 % (Missile verrouilleur 84 %, Protocole de ciblage 66 %) |
| Verrouillage + Feu à volonté | 61 à 83 %, Feu à volonté 87 % |

Un taux au-dessus de 100 % vient des lancements en plus (une carte relancée compte deux fois).

---

## Pistes, à décider par l'utilisateur

1. **Verrouillage** : le deck le plus fort, et de loin contre le Boss. Pistes : baisser le
   Verrouillage posé (Missile verrouilleur 5 → 4, par exemple), ou faire baisser le Verrouillage
   plus vite. À voir avec le réglage des autres cartes.
2. **Surcharge** : faible en moyenne pour le bot, mais capable d'exploser (Surcharge 268, coup de
   518). C'est le profil « combo » attendu : la question est de savoir si le plafond est acceptable.
   Lanceur incandescent n'a déjà qu'une munition, mais Feu à volonté le lance deux fois (Surcharge
   ×4, figée). Pistes : plafonner la Surcharge, ou empêcher Feu à volonté de relancer les cartes qui
   multiplient la Surcharge.
3. **Feu à volonté** : surtout fort avec des missiles simples (Boss : 37 → 15 PV perdus). Pas de
   problème d'explosion à lui seul ; l'explosion vient de la Surcharge.
4. **Limite du bot** : il joue mal les combos sur plusieurs tours. Un **essai à la main** du deck
   Surcharge (dans le jeu, ou dans l'éditeur avec un deck imposé) dirait mieux ce qu'un joueur peut
   en faire.
