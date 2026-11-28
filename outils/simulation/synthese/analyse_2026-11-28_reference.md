# Synthèse de simulation — campagne de référence — 28 novembre 2026

*Première campagne d'équilibrage avec les cartes des lots 0 à 5 de `specs/plan-cartes.md` (Laser,
Lanceur de missiles, module principal), **avant le réglage des valeurs** par l'utilisateur. Elle sert
de point de départ : on refera la même campagne après le réglage pour comparer.*

## État du jeu testé

| | |
|---|---|
| **Date de la campagne** | 2026-11-28, 15 h 47 |
| **Code** | branche `devjeux` après la PR #83 (`main` au commit `4310b44`). Aucune règle de jeu modifiée pour la simulation |
| **Règles** | Moteur de la refonte (`src/gameplay/combat.py`) avec les mécaniques des lots 1 à 5 : famille Laser, Surcharge (pose, multiplication, gel), Verrouillage, lancements en plus (Feu à volonté, Protocole laser, Protocole d'urgence, Bouclier stabilisé), retrait de bouclier, bonus calculés |
| **Joueur** | Principal 60 PV, Lanceur de missiles 20 PV (avant gauche). 3 électricité, 5 cartes par tour. Deck **« départ »** : deck de départ (Laser ×4, Bouclier ×4, Protéger le vaisseau, Réparation) + 1 carte du Lanceur au hasard. Deck **« étoffé »** : le même + 5 cartes hors Base tirées au hasard parmi celles des deux modules |
| **Cartes** | Les 62 cartes jouables de `config/cartes.json`, valeurs actuelles (non réglées) |
| **Ennemis** | Les 6 ennemis de `config/ennemis.json`, coefficient 1, placement du jeu |
| **Joueur automatique** | Bot « recherche » en faisceau (6 états par profondeur, noté après la réponse ennemie simulée), qui estime aussi la valeur de la Surcharge, du Verrouillage et des lancements en plus sur les tours suivants |
| **Volume** | 2 000 combats du bot aléatoire (robustesse), 42 de validation, **1 260 combats du bot de recherche** (21 flottes × 2 decks × 30), **300 enchaînements** des niveaux 2 à 10 |
| **Durée** | 2 min 59 s sur 20 cœurs (Windows) |
| **Reproduire** | `python -m outils.simulation.combats --graines 30 --robustesse 2000 --enchainements 300 --graine 1` ; résultats bruts dans `outils/simulation/resultats/2026-11-28_1547_combats.*` (non versionnés) |

**Limites** : pas de partie complète (ni Station, ni Aventure, ni récompense entre les combats).
L'enchaînement est approché : un combat par niveau, PV du principal reportés, aucun soin hors combat.
Le bot ne voit que le tour suivant ; il estime la suite (Surcharge, Verrouillage, lancements en
plus) avec des règles simples. Le deck étoffé tire ses cartes au hasard : **les combos (Surcharge
puis Amplificateur, Feu à volonté) n'y sont presque jamais réunis**.

---

## En bref

1. **Le moteur tient** : 3 302 combats isolés et 300 enchaînements, **aucune erreur, aucune règle
   cassée**, aucun combat enlisé.
2. **54 % des parties battent le Boss** sur l'enchaînement (45 % le 11 novembre avec 19 cartes) :
   les nouvelles cartes rendent le joueur un peu plus fort.
3. **Les niveaux à un ennemi (2 à 5) sont toujours trop faciles** : 100 % de victoires, 0,4 à
   6 PV perdus.
4. **Le nettoyeur reste l'ennemi qui fait perdre** : il est dans les **5 paires les plus
   meurtrières**. Nettoyeur + Puzzle avec le deck de départ : 53 % de victoires, 51 PV perdus en
   moyenne sur 60.
5. **Le Boss** : 63 % de victoires avec le deck de départ, 97 % avec un deck étoffé ; il tue
   surtout les principaux déjà entamés (63 parties perdues sur 138 meurent contre lui).
6. **Les cartes de combo sont presque jamais jouées** : Amplificateur (4 %), Lanceur incandescent
   (5 %) et Bouclier stabilisé (1 %) ont besoin d'autres cartes pour servir, que le deck tiré au
   hasard n'a presque jamais. **Feu à volonté** (44 %) ne montre rien d'inquiétant ici, mais le combo
   à surveiller n'a pas pu se former : il faut un essai ciblé (§5).

---

## 1. Robustesse

| Étude | Combats | Exceptions | Combats avec une règle cassée |
|---|---|---|---|
| Bot aléatoire (robustesse) | 2 000 | 0 | 0 |
| Validation (les deux bots) | 42 | 0 | 0 |
| Bot de recherche (équilibre) | 1 260 | 0 | 0 |
| Enchaînements (bot de recherche) | 300 parties | 0 | 0 |

**Validation du bot** : sur les mêmes combats, le bot de recherche gagne 98 % (16,8 PV perdus) et
le bot aléatoire 48 % (40,5 PV perdus). Le bot joue nettement mieux que le hasard.

## 2. Difficulté par flotte

Victoires et PV du principal perdus (moyenne), sur 30 combats par ligne.

| Flotte | Deck de départ | Deck étoffé |
|---|---|---|
| Un ennemi seul (5 flottes) | 100 %, 0,4 à 5,9 PV | 100 %, 1,2 à 5,1 PV |
| Pat + Pat | 100 %, 7,8 PV | 100 %, 8,5 PV |
| **Pat + Nettoyeur** | **77 %, 42,5 PV** | 100 %, 19,6 PV |
| **Nettoyeur + Nettoyeur** | **90 %, 31,5 PV** | 100 %, 20,0 PV |
| **Nettoyeur + Petit Jean** | 93 %, 19,0 PV | 100 %, 13,4 PV |
| **Nettoyeur + Puzzle** | **53 %, 50,8 PV** | **90 %, 33,5 PV** |
| Nettoyeur + Miroir | 100 %, 15,3 PV | 100 %, 14,3 PV |
| Petit Jean + Petit Jean | 93 %, 23,1 PV (18,7 tours) | 100 %, 5,4 PV |
| Puzzle + Puzzle | 100 %, 23,2 PV | 100 %, 15,2 PV |
| Autres paires | 100 %, 7 à 22 PV | 100 %, 4 à 16 PV |
| **Boss** | **63 %, 53,2 PV** | 97 %, 25,0 PV |

- **Le Lanceur de missiles est détruit dans 38 % des combats**, au tour 4,7 en moyenne ; avec Le
  puzzle, 70 à 100 % des fois. Il laisse alors 2,3 cartes en Hors service.
- **Miroir** renvoie jusqu'à 30 dégâts par combat (Miroir + Miroir), sans faire perdre de combat.
- **Petit Jean + Petit Jean** avec le deck de départ dure longtemps (18,7 tours en moyenne).

## 3. Enchaînement des niveaux 2 à 10

| Niveau | Parties encore en vie | PV du principal au début |
|---|---|---|
| 2 à 6 | 100 % | 60 → 55 |
| 7 | 99 % | 45,5 |
| 8 | 94 % | 40,9 |
| 9 | 87 % | 35,2 |
| 10 (Boss) | 75 % | 32,9 |

**54 % des parties battent le Boss.** Les pertes : Boss (63), Nettoyeur + Puzzle (28), Nettoyeur +
Pat (17), Nettoyeur + Petit Jean (9), Nettoyeur + Nettoyeur (8), Miroir + Nettoyeur (6), autres (8).
Sans soin entre les combats, le principal arrive au Boss avec environ la moitié de ses PV : dans le
vrai parcours, les Stations et les récompenses aideront.

## 4. Cartes

Le « taux de jeu » est la part des fois où la carte était en main et a été jouée. Il est trompeur
pour une carte présente en plusieurs exemplaires quand l'électricité manque (Bouclier : 23 %, mais
13 % de toute l'électricité dépensée, deuxième carte après le Laser).

**Très jouées** (plus de 90 %) : Missile verrouilleur (95 %), Missile de couverture, Ogive
surchauffée, Mini-missile (93 %), Missile thermique, Laser d'appoint, Réacteur en surrégime (90 %).
Les cartes du Lanceur à 1 électricité sont presque toujours jouées.

**Peu jouées** (moins de 20 %) :

| Carte | Coût | Taux | Lecture probable |
|---|---|---|---|
| Bouclier stabilisé | 3 | 1 % | « Les Boucliers de base sont lancés 1 fois de plus » : 3 électricité, tout le tour, pour un gain qui ne vient qu'aux tours suivants |
| Amplificateur | 1 | 4 % | « Multiplie votre Surcharge par 2 » : ne vaut rien sans Surcharge déjà posée, rarement réunie avec une carte de Surcharge |
| Lanceur incandescent | 2 | 5 % | même chose (multiplie et gèle la Surcharge) |
| Protocole d'analyse | 1 | 13 % | « Piochez 2 cartes » : 1 électricité pour des cartes qu'on n'a plus de quoi jouer |
| Blindage ciblé | 2 | 14 % | Bouclier de 8 pour 2 électricité, contre 4 pour 1 avec le Bouclier |
| Torpille arrière | 1 | 15 % | ne sert que si la ligne arrière ennemie est occupée |
| Réparation complète | 2 | 19 % | Répare 25 : utile seulement quand le principal est bien entamé |

Le bot ne voit que le tour suivant, donc **il sous-estime les cartes qui préparent** (Surcharge
avant Amplificateur, lancements en plus). Un faible taux ne veut pas forcément dire une carte
faible : à lire avec l'essai ciblé du §5.

## 5. Le combo Surcharge et Feu à volonté (point à surveiller)

Feu à volonté a été joué 59 fois (44 % des fois où il était en main), sans résultat anormal visible.
Mais le combo noté dans `plan-cartes.md` (Réacteur en surtension, Post-combustion, Amplificateur,
Lanceur incandescent, relancés par Feu à volonté) **n'a presque jamais été réuni** : le deck étoffé
tire 5 cartes au hasard parmi une cinquantaine.

**Essai proposé** : 30 combats par flotte avec un deck de départ auquel on ajoute exprès les cartes
du combo (par exemple Réacteur en surtension, Post-combustion, Amplificateur, Lanceur incandescent,
Feu à volonté), comparés au même deck sans Feu à volonté. Il faut une petite option dans
`combats.py` (deck imposé). Environ 1 minute.

---

## Pistes, à décider par l'utilisateur

1. **Niveaux 2 à 5 trop faciles** : plus de PV ou de dégâts pour les ennemis seuls, ou des paires
   plus tôt.
2. **Le nettoyeur** : c'est lui qui fait perdre les paires. Baisser ses dégâts, ou le réserver aux
   niveaux plus avancés.
3. **Cartes peu jouées** : par exemple Bouclier stabilisé à 2 électricité, Blindage ciblé plus fort
   ou à 1 électricité, Protocole d'analyse à 0 électricité. Ce sont des **exemples**, à régler dans
   l'éditeur.
4. **Essai ciblé du combo Surcharge et Feu à volonté** (§5) avant de toucher à ces cartes.
5. Après le réglage dans l'éditeur, **refaire cette même campagne** pour comparer.
