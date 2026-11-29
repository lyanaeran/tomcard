# Synthèse de simulation — refonte des ennemis — 28 novembre 2026

*Première campagne avec les ennemis de `specs/refonte-ennemis.md` : valeurs de base plus faibles,
6 nouveaux ennemis, difficulté des Primes tirée (nombre d'ennemis et coefficient). À comparer à la
campagne de référence du même jour (`analyse_2026-11-28_reference.md`).*

## État du jeu testé

| | |
|---|---|
| **Code** | branche `devjeux`, PR #85 (commit `ea62b7f`) |
| **Ennemis** | les 11 ennemis d'une case de `config/ennemis.json` (5 revus, 6 nouveaux) et le Boss inchangé |
| **Combats isolés** | 78 flottes (11 ennemis seuls, 66 paires, le Boss) × 2 decks × 20 = **3 120 combats**, coefficient **×1** (valeurs de base) |
| **Enchaînement** | **300 parties** approchées des niveaux 2 à 10 : à chaque niveau, une flotte tirée **comme une Prime du jeu** (niveaux 2 à 5 : 1 ou 2 ennemis, ×1 à ×2 ; niveaux 6 à 9 : 1 à 3 ennemis, ×1,5 à ×3), deck de départ jusqu'au niveau 5 puis étoffé, PV du principal reportés, **aucun soin** |
| **Robustesse** | 2 000 combats du bot aléatoire, 156 de validation |
| **Durée** | 3 min sur 20 cœurs |
| **Reproduire** | `python -m outils.simulation.combats --graines 20 --robustesse 2000 --enchainements 300 --graine 1` ; résultats bruts `outils/simulation/resultats/2026-11-28_1903_combats.*` |

**Limites** : le bot ne voit que le tour suivant ; l'enchaînement n'a ni Station, ni Aventure, ni
récompense, et le bot ne choisit pas sa difficulté (il prend la Prime qu'on lui tire).

---

## En bref

1. **Le moteur tient** : plus de 5 000 combats, **aucune erreur, aucune règle cassée**.
2. **À ×1, tout est très facile** : un ennemi seul ou une paire coûte **0 à 1,4 PV** au principal
   avec le deck de départ (0,5 en moyenne pour une paire). Le Lanceur n'est presque plus détruit
   (1 % des combats, contre 38 % avant).
3. **Mais l'enchaînement est très dur : 16 % des parties battent le Boss** (54 % avant). Ce sont
   les **coefficients** qui font la difficulté : un coefficient multiplie **à la fois les PV et les
   dégâts**, donc ×2 rend un combat environ **4 fois plus dur**, et ×3 environ 9 fois.
4. **Le niveau 6 est un mur** : 57 parties y meurent sur 300 (jusqu'à 3 ennemis, jusqu'à ×3).
5. **Le Mécano bloque des combats** : il se répare lui-même. À ×3 il a 75 PV et se rend 15 PV par
   tour, plus que ce que le deck de départ inflige : le combat ne finit jamais. C'est la première
   cause d'enlisement (62 parties enlisées sur 300, dont plus de la moitié avec un Mécano).
6. **Miroir** provoque aussi des enlisements : le bot refuse de frapper à travers un gros Renvoi.
   C'est surtout une faiblesse du bot.

---

## 1. Combats isolés à ×1 (deck de départ)

| | Victoires | PV du principal perdus (moyenne) | Tours |
|---|---|---|---|
| Un ennemi seul (11) | 100 % | 0 à 0,5 | 1,2 (Nettoyeur) à 4,5 (Petit Jean) |
| Une paire (66) | 99,7 % | 0,5 en moyenne, 1,4 au pire (Puzzle + Tireur) | 3,5 à 5,7 |
| Boss | 70 % | 51,8 | 14,4 |

Seule exception : **Mécano + Mécano** s'enlise toujours (les deux se réparent l'un l'autre).

## 2. Enchaînement des niveaux 2 à 10

| Niveau | Parties encore en vie | PV du principal (survivants) |
|---|---|---|
| 2 | 100 % | 60,0 |
| 3 | 96 % | 57,6 |
| 4 | 88 % | 55,6 |
| 5 | 82 % | 54,9 |
| 6 | 75 % | 53,9 |
| 7 | 53 % | 47,2 |
| 8 | 41 % | 43,3 |
| 9 | 30 % | 42,4 |
| 10 (Boss) | 18 % | 43,7 |

**16 % de parties gagnées.** Sur les 253 parties perdues : **191 morts** du principal (dont 57 au
niveau 6) et **62 combats enlisés** (le combat dure plus de 40 tours), surtout contre le Mécano et
Miroir.

## 3. Pourquoi le coefficient pèse autant

Un coefficient multiplie les PV de l'ennemi **et** ses dégâts. Le combat dure donc ×c tours, et
chaque tour fait ×c dégâts : les dégâts subis sont multipliés par environ **c²**.

| Coefficient | PV × | Dégâts par tour × | Dégâts subis sur le combat × |
|---|---|---|---|
| ×1,5 | 1,5 | 1,5 | ≈ 2,3 |
| ×2 | 2 | 2 | ≈ 4 |
| ×3 | 3 | 3 | ≈ 9 |

Avec 3 ennemis à ×3 au niveau 6, le deck étoffé ne suit pas.

---

## Pistes, à décider par l'utilisateur

1. **Le coefficient** : le faire porter sur **un seul des deux** (les PV, ou les dégâts), ou garder
   les deux avec des coefficients plus petits (par exemple ×1 à ×1,5 au début, ×2 au plus ensuite).
2. **Le Mécano** : ne plus se réparer lui-même, ou ne réparer que les autres, ou plafonner ce qu'il
   rend par combat.
3. **Le niveau 6** : moins de 3 ennemis ou un coefficient plus bas tant que le deck est jeune.
4. **Valeurs de base** : à ×1, tout est très facile ; c'est voulu au début (décision 1), mais ça
   laisse au coefficient tout le travail.
5. **Miroir** : rien à changer côté jeu pour l'instant (le bot frappe mal à travers un Renvoi).
