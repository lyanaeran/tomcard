# Proposition : le Tournoi

*Document de travail, hors numérotation (cf. [specs.md](specs.md)). **Rien n'est codé.** Les choix
marqués « décision utilisateur » sont validés (2026-12-13) ; les autres valeurs sont des **valeurs
inventées** ou des **propositions**, à ajuster. ✱ = mécanique qui n'existe pas encore dans le
moteur.*

## 1. Intention (décision utilisateur, 2026-12-13)

- Nouvelle étape du parcours : un **Tournoi** en trois combats, **quart de finale, demi-finale,
  finale**.
- Une **défaite ne tue pas** : le principal reste à **1 PV**, le Tournoi s'arrête et on propose une
  réparation, comme à la Station service.
- Chaque tour gagné rapporte de l'**Argent** et une **carte** : Commune en quart, Rare en demie,
  Légendaire en finale.
- Les adversaires ne sont pas des ennemis à cycle fixe mais **des vaisseaux comme le joueur** ✱,
  avec des modules et un deck pré-construit, joués par une **IA** ✱ ; on ne sait pas ce qu'ils vont
  jouer.

### 1.1 Repère de valeur

- Une Prime rapporte environ 10 € aux niveaux 2 à 5 et 20 € aux niveaux 6 à 9, plus une carte
  (parcours.md §2.1).
- Un Tournoi gagné rapporte **70 € et 3 cartes** (Commune, Rare, Légendaire) pour **un seul
  niveau** : environ 3 à 4 Primes d'un coup. C'est le prix du risque : trois combats d'affilée avec
  les PV du principal qui ne remontent pas entre eux.

### 1.2 Réponses de l'utilisateur (2026-12-13)

| # | Question | Décision utilisateur |
|---|---|---|
| 1 | Place dans le parcours | **Nouvelle étape** au choix du niveau, **1 chance sur 30** |
| 2 | Niveaux occupés | **Un seul niveau** pour les trois combats |
| 3 | S'arrêter en route | **Oui** : après chaque victoire, « Continuer le tournoi » ou « Se retirer » avec ses gains |
| 4 | Réparation après une défaite | **Réparer payant et répétable** : +20 PV au principal pour 20 €, autant de fois qu'on veut |
| 5 | Carte gagnée | **Une candidate par module équipé**, de la rareté du tour, **palier du module ignoré** ; on en prend une ou on passe |
| 6 | Argent gagné | **Prix fixes : 10 € (quart), 20 € (demie), 40 € (finale)**, à la place des 5 € par ennemi détruit |
| 7 | Adversaires | **Des vaisseaux comme le joueur**, avec modules et deck pré-construit, joués par une IA ; plus difficiles en finale |
| 7a | Contenu des adversaires | **Mêmes modules et mêmes cartes** que le joueur (`config/modules.json`, `config/cartes.json`) |
| 7b | Ce que voit le joueur | **Rien de sa main** : pas d'intention ; on voit ses modules, PV, statuts et le nombre de cartes de sa pioche, de sa main et de sa défausse ; la carte jouée s'affiche un instant et va au journal de combat |
| 7c | Victoire | **Principal adverse détruit**, mêmes règles que pour le joueur (combat.md §3.4) |
| 7d | Difficulté | **Deck et modules seulement** : même IA et mêmes règles (3 électricité, 5 cartes piochées) pour tous les adversaires |
| 7e | Decks | **3 decks par tour** (9 en tout), tirés au hasard, **renforcés selon le niveau** de la partie |

## 2. Règles

### 2.1 Place dans le parcours

- Nouveau `TypeEtape.TOURNOI`, **1 chance sur 30** par proposition (décision utilisateur).
- *Proposition* : **pas avant le niveau 3** (au niveau 2, le deck n'a gagné qu'une carte), et jamais
  au niveau du Boss.
- Avec les fréquences de [proposition-etapes-non-combat.md](proposition-etapes-non-combat.md)
  §2.3 : 1/30 Station service, 2/30 Planète commerciale, 1/30 Tournoi, 3/30 Aventure, reste
  **23/30 Prime**. Environ **0,6 Tournoi proposé par partie** (18 propositions libres des niveaux
  3 à 9).
- Le Tournoi occupe **un seul niveau** (décision utilisateur) : on passe au niveau suivant après la
  finale, après un retrait ou après une défaite.

### 2.2 Déroulement

1. **Inscription** : écran du tableau (quart, demie, finale) avec les gains de chaque tour.
   L'inscription est gratuite (*proposition*). « S'inscrire » mène au quart ; « Renoncer » passe
   au niveau suivant sans rien gagner (*proposition* : le choix du niveau est déjà fait).
2. **Combat** contre l'adversaire du tour (§3). PV du principal reportés comme d'habitude ; les
   secondaires repartent à leurs PV max à chaque combat (combat.md §3.4).
3. **Victoire** : gain du tour, à la place de la récompense normale de combat :
   - Argent : **10 € / 20 € / 40 €** (décision utilisateur) ;
   - carte : **une candidate par module équipé**, de rareté **Commune / Rare / Légendaire** selon le
     tour, **sans tenir compte du palier** du module ; on en prend une ou on passe ; la carte est
     rattachée au module qui l'a proposée, comme en fin de combat (modules-cartes.md §6, §12.4).
     Si un module n'a aucune carte de cette rareté, on redescend d'une rareté (même règle qu'en
     combat).
   - puis **« Continuer le tournoi »** (tour suivant) ou **« Se retirer »** (niveau suivant, gains
     gardés). Après la finale, seul « Continuer » (niveau suivant).
4. **Défaite** : pas de fin de partie. Le principal est remis à **1 PV**, les gains des tours
   précédents sont gardés, le Tournoi s'arrête. Écran **Réparer** : +20 PV au principal pour 20 €,
   **répétable** tant qu'on a l'Argent et que le principal n'est pas plein (même règle que
   `reparer_principal`, parcours.md §2.2), puis « Partir » (niveau suivant).

### 2.3 Exemple chiffré

Tournoi pris au niveau 6 avec 25 € et un principal à 45/60 PV :
- quart gagné, principal à 38 PV : +10 € (35 €), une Commune du Lanceur ;
- demie gagnée, principal à 22 PV : +20 € (55 €), une Rare du principal ;
- le joueur se retire (22 PV, c'est trop risqué pour la finale) : il repart avec 55 € et 2 cartes.
- S'il avait joué la finale et perdu : principal à 1 PV, il paie 2 réparations (40 €) pour
  repartir à 41 PV avec 15 €.

## 3. Les adversaires ✱

### 3.1 Un adversaire

- Un **vaisseau** fait des modules du jeu (principal, Lanceur de missiles, puis les modules à
  venir), placés sur la grille ennemie (2 lignes × 3 colonnes, combat.md §3.1.1), avec un **deck
  pré-construit** de cartes de `config/cartes.json` rattachées à ses modules (décisions
  utilisateur 7, 7a).
- Mêmes règles que le joueur (décision utilisateur 7d) : **3 électricité et 5 cartes piochées par
  tour**, munitions, pile Hors service quand un module est détruit, statuts sur ses modules.
- **Il perd quand son principal est détruit** (décision utilisateur 7c).
- **Ordre du tour** (*proposition*) : le joueur joue, puis l'adversaire joue toute sa main, comme
  le tour ennemi actuel (combat.md §3.7).
- **Pas d'intention** (décision utilisateur 7b) : on voit ses modules, PV et statuts, et le nombre
  de cartes de sa pioche, de sa main et de sa défausse. Chaque carte jouée par l'adversaire
  s'affiche un instant sur l'écran et entre dans le journal de combat (`Combat.journal`).

### 3.2 Les 9 decks (décision utilisateur 7e ; contenu proposé, valeurs inventées)

Trois decks par tour, l'un d'eux tiré avec la graine de la partie et le niveau. Les listes exactes
de cartes restent à écrire (§6, question 1) ; voici leur gabarit :

| Tour | Modules | Deck | Idée des trois decks |
|---|---|---|---|
| Quart | principal seul | 10 cartes : les Base + 6 Communes | « Lasers » (attaque), « Tortue » (boucliers, réparation), « Incendiaire » (incendie) |
| Demie | principal + Lanceur de missiles | 14 cartes : Communes + 2 Rares | « Missiles », « Laser et bouclier », « Verrouillage » |
| Finale | principal + Lanceur, modules améliorés (+10 PV max chacun) | 16 cartes : Communes + 4 Rares + 1 Légendaire | trois decks proches d'un bon deck de joueur en fin de partie |

**Renforcement selon le niveau** (décision utilisateur 7e ; valeur inventée) : le principal
adverse gagne **+5 PV max par niveau au-delà du 3**. Exemple : la finale au niveau 8 a un principal
à 60 + 10 + 25 = 95 PV.

### 3.3 L'IA ✱

- *Proposition* : reprendre le bot de la simulation (`outils/simulation/bot.py`, recherche en
  faisceau), qui sait déjà jouer les cartes du joueur, en le déplaçant dans `src/gameplay/`
  (`ia.py`) : le jeu ne peut pas importer `outils/`. La simulation l'importera de là.
- Même IA pour tous les adversaires (décision utilisateur 7d).
- Tirage aléatoire injecté (`random.Random`), comme partout (src/gameplay/CLAUDE.md).
- **À mesurer** : la recherche en faisceau doit rester assez rapide sous Pyodide (web, iPhone).
  Si elle est trop lente, réduire la largeur ou la profondeur pour l'adversaire.

## 4. Implémentation proposée

### 4.1 Le combat à deux vaisseaux ✱ (le gros morceau)

Aujourd'hui, `Combat` oppose le vaisseau du joueur à des `Ennemi` à cycle fixe. Il faut qu'il
sache opposer deux vaisseaux qui jouent des cartes :

- notion de **camp** dans `Combat` : la résolution d'une carte se fait **par rapport au camp qui la
  joue** (« Ennemi Unique » joué par l'adversaire vise un module du joueur, « Module Principal »
  vise son propre principal) ;
- modules adverses sur la grille ennemie, avec les statuts des modules (bouclier, incendie, renvoi,
  leurre, verrouillage) ;
- tour de l'adversaire : pioche, électricité, cartes jouées par l'IA, défausse, au lieu des
  intentions ;
- fin de combat : principal adverse détruit = victoire.

*Proposition* : commencer par une **étude du code** (lot 1) pour chiffrer ce changement avant de
l'engager ; c'est le changement de moteur le plus important depuis la refonte.

### 4.2 Données

- Nouveau `config/adversaires.json` : id, nom, tour (`quart`, `demi`, `finale`), modules
  (type, emplacement, PV max en plus), cartes (ids), image. Son tableau **généré**
  `config/adversaires.md` (`python -m outils.tableau_adversaires`, test qui échoue tant qu'il n'est
  pas à jour), comme les cartes, modules et ennemis.

### 4.3 Parcours (dans `src/gameplay/`)

- `parcours.py` : `TypeEtape.TOURNOI`, `PROBABILITE_TOURNOI = 1/30`, pas avant le niveau 3.
- `tournoi.py` (à ajouter à `FICHIERS_A_MONTER` dans `src/web/app.js`) : `EtatTournoi` (tour
  atteint, adversaire tiré, gains), `adversaire_du_tour`, `gain_du_tour`, `se_retirer`,
  `defaite_tournoi` (principal à 1 PV) ; **sauvegardé dans `Partie`** (*proposition* : quitter
  entre deux tours reprend au même tour ; un combat quitté en cours recommence, comme aujourd'hui,
  contre le **même** adversaire puisqu'il est tiré avec la graine).
- `deroulement.py` : `Ecran.TOURNOI` (inscription, résultat du tour, réparation) et branchement
  du combat de Tournoi dans `conclure_combat` / `resoudre_fin_combat` (une défaite de Tournoi ne
  termine pas la partie).
- Réparer après une défaite : réutilise `reparer_principal` (20 €, +20 PV).

### 4.4 Affichage (PC et web)

- Écran Tournoi : tableau des trois tours et leurs gains, puis résultat du tour (Argent, choix de
  carte, Continuer / Se retirer) ou réparation.
- Combat : grille ennemie avec les modules adverses (images de modules existantes), compteurs de
  pioche, main et défausse adverses, carte jouée par l'adversaire affichée un instant.
- Images à fournir : icône Tournoi au choix du niveau, fond de l'écran Tournoi, portrait ou nom de
  chaque adversaire (*proposition*).

### 4.5 Tests

- Combat à deux camps : une carte de l'adversaire vise bien le joueur, statuts des deux côtés,
  victoire au principal adverse détruit, cartes Hors service côté adverse.
- IA : joue seulement des cartes jouables, même résultat pour la même graine.
- Tournoi : gains 10/20/40 €, rareté imposée et palier ignoré, retrait, défaite à 1 PV sans fin
  de partie, réparation répétable, reprise au bon tour, renforcement selon le niveau.

### 4.6 Ordre de réalisation (une PR par lot)

| Lot | Contenu |
|---|---|
| 1 | Étude du combat à deux vaisseaux : ce qu'il faut changer dans `Combat`, chiffrage ; rien n'est branché |
| 2 | Combat à deux camps et IA déplacée dans `src/gameplay/` (`pytest`) |
| 3 | `config/adversaires.json`, les 9 decks, tableau généré ; **simulation bot contre adversaires** pour régler les decks (volume à proposer, avec ton accord) |
| 4 | Étape Tournoi dans le parcours : inscription, gains, retrait, défaite, réparation, sauvegarde (`pytest`) |
| 5 | Écrans PC et web, images |

## 5. Retiré ou écarté

- Ennemis tirés dans le pool habituel avec une difficulté croissante, ou champions dédiés à cycle
  fixe : écartés au profit des adversaires à deck (décision utilisateur 7, 2026-12-13).
- Intention affichée pour l'adversaire, ou deck consultable : écartés (décision utilisateur 7b).
- Bonus d'électricité ou IA plus fine en finale : écartés (décision utilisateur 7d).

## 6. Questions ouvertes

1. **Liste exacte des cartes** des 9 decks (à concevoir ensemble, avec le skill `designer-contenu`).
2. **Pas avant le niveau 3** : d'accord ?
3. **Renforcement** de +5 PV max par niveau au-delà du 3 : la bonne mesure ?
4. **Ordre du tour** : le joueur d'abord, puis l'adversaire (comme contre les ennemis) ?
5. **Noms et images** des adversaires : des noms seulement, ou un portrait par adversaire ?
6. **Inscription** gratuite, et « Renoncer » possible à l'écran d'inscription ?
