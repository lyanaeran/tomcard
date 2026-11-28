# Refonte des ennemis et des flottes

*Document de travail, hors numérotation (cf. [specs.md](specs.md)). Commencé le 2026-11-28 à la
demande de l'utilisateur, après la simulation de référence du même jour
(`outils/simulation/synthese/analyse_2026-11-28_reference.md`). **Rien n'est codé.** Les valeurs
chiffrées de ce document sont des **propositions de l'agent (valeurs inventées)** tant qu'elles ne
sont pas marquées « décision utilisateur ».*

**Tous les ennemis proposés** (valeurs revues et nouveaux ennemis), au format de
`config/ennemis.json` : [proposition-ennemis.json](proposition-ennemis.json), avec leur tableau
lisible **généré** [proposition-ennemis.md](proposition-ennemis.md) (PV et valeurs aux tours 1 à 6,
et avec les coefficients ×1,5 et ×2). C'est là qu'on modifie les valeurs proposées, puis
`python -m outils.tableau_proposition_ennemis`.

## 1. Décisions de l'utilisateur (2026-11-28)

1. **Les niveaux 2 à 5 peuvent rester faciles** : c'est le moment où le joueur construit son deck.
2. **Mieux équilibrer les ennemis entre eux**, en jouant sur leurs **PV** et leurs **dégâts**.
3. **Deux ennemis possibles dès le départ**, avec moins de PV ou de dégâts chacun.
4. **Ordre de grandeur, pas une règle** : au début, avec un deck de départ, un combat facile coûte
   **une dizaine de PV au plus** au principal. Ça dépend du combat : un joueur qui choisit une
   difficulté plus haute peut perdre plus (précision de l'utilisateur, 2026-11-28).
5. **Régler ensemble les PV des modules du joueur et ceux des ennemis.**
6. **Composition des combats (Prime)** :
   - **niveaux 2 à 5** : **1 ou 2 ennemis**, avec un **coefficient de difficulté** ; le joueur
     **connaît les deux en choisissant** son prochain niveau. Deux Primes proposées au même niveau
     n'ont donc pas forcément la même difficulté ;
   - **après le niveau 5** : **1 à 3 ennemis** tirés au sort, avec là aussi une difficulté connue
     au choix.
7. **Plus d'ennemis, et plus variés.**
8. **Valeurs de base faibles, coefficient qui monte** (réponse à la question du §3.1) : les valeurs
   de base décrivent un ennemi facile, affronté à deux ; la difficulté monte avec le coefficient
   (×1, ×1,5, ×2…), qui reste au moins égal à 1.
9. **Le nettoyeur, « fragile mais dangereux »** : 10 PV, Attaque 3 ×2 chaque tour (6 par tour),
   plutôt qu'un canon qui recharge ou de simples chiffres baissés.
10. **Valeurs de base du §3.2 acceptées comme point de départ**, à vérifier par simulation puis à
    ajuster.
11. **PV des modules inchangés pour l'instant** : principal 60, Lanceur 20 ; les ennemis plus faibles
    suffiront peut-être à protéger le Lanceur, à voir en simulation.
12. **Nombre d'ennemis et difficulté tirés indépendamment.** Affichage au choix du niveau :
    - la **difficulté** est une **barre** : vide = coefficient ×1, pleine = ×5 (×5 n'est pas
      proposé au début) ;
    - les **ennemis** sont une **petite tête de mort par ennemi**, et plus tard une **grosse** pour un
      ennemi sur 2 cases.
13. **Récompense** : **plus d'Argent** avec le coefficient et avec le nombre d'ennemis. La rareté des
    cartes ne dépend pas de la difficulté du combat mais du **niveau du vaisseau** (à noter pour
    plus tard : une petite chance de carte Rare même avec un module de niveau 1).
14. **Premier lot de nouveaux ennemis** : la Mèche et le Gros Canon (sans mécanique nouvelle ; le
    Rempart est retiré, décision 22), le Tireur d'élite, le Saboteur, l'Incendiaire et le Mécano
    (une mécanique nouvelle chacun, §5.2). Le Kamikaze, la Ruche, le Brouilleur et le Voleur restent
    des idées pour plus tard.
15. **Coefficients ronds seulement** (×1, ×1,5, ×2, ×2,5…) ; l'arrondi à l'inférieur du moteur ne
    change pas. La barre de difficulté avance donc par crans.
16. **Coefficient maximal : ×2 jusqu'au niveau 5, ×3 jusqu'au niveau 9** (×5 plus tard).
17. **Argent d'une Prime : 5 € × ennemis détruits × coefficient**, arrondi (montants à revoir avec
    les prix de la Station).
18. **Tireur d'élite** : Attaque 3 sur le module principal, chaque tour.
19. **Saboteur** : Verrouillage 2 sur le module le plus proche, chaque tour ; la valeur augmente
    pendant le combat (+1 tous les 3 tours : Verrouillage 3 au tour 4).
20. **Incendiaire** : Incendie 2 sur le module le plus proche, chaque tour ; +1 tous les 3 tours
    (Incendie 3 au tour 4). L'Incendie d'un module est **absorbé par son bouclier**, comme partout
    (combat.md §3.5.2) : 6 d'Incendie sur un bouclier de 4 font 2 dégâts, et le bouclier disparaît.
21. **Mécano** : répare de 5 l'allié qui a perdu le plus de PV (lui-même compris), chaque tour,
    +1 tous les 3 tours ; il n'attaque pas.
22. **La Mèche** acceptée telle quelle. **Le Rempart retiré** : poser des boucliers est déjà le rôle
    d'un ennemi existant (Petit Jean). **Le Gros Canon** occupe **une seule case** ; son cycle
    (Bouclier 6, rien, Attaque 12) **boucle**.
23. **Ajustements** (relecture du tableau de la proposition) : les dégâts de **Petit Jean** et de
    **Miroir** n'augmentent plus avec les tours ; le **Renvoi de Miroir** augmente de 1 tous les
    3 tours ; **le Gros Canon** passe à **20 PV**, et ses dégâts partent de **10** et augmentent de
    **1 par tour** (12 à son premier tir, au tour 3). Les autres valeurs du tableau sont acceptées.
24. **Affichage d'une Prime au choix du niveau** : seulement les têtes de mort et la barre, **sans
    texte** (ni description, ni coefficient écrit).
25. **Les Primes d'un même niveau ont toutes une difficulté différente**, par le nombre d'ennemis ou
    par le coefficient.
26. **Le Renvoi baisse de 1 par tour**, comme les autres statuts, au lieu de disparaître après un
    tour (retour de l'utilisateur après ses essais) ; il baisse toujours aussi de ce qu'il renvoie.
    Valeurs baissées en conséquence : **Miroir pose 2** (+1 tous les 3 tours), **Bouclier
    réfléchissant 3**, **Bouclier miroir 2**, **Protocole de riposte : Renvoi 3** (bouclier 5
    inchangé).
27. **Fuite** : **Le Mécano et Petit Jean fuient** si, **à la fin du tour ennemi du tour 10** ou
    plus tard, il ne reste plus qu'eux en vie. Le combat est alors **gagné** (carte de récompense
    comme d'habitude) ; les ennemis qui ont fui **ne rapportent pas d'Argent**. Évite les combats
    sans fin (Mécano qui se répare, Petit Jean et son bouclier).
28. **Coefficient** : on garde le coefficient sur les PV et les dégâts. Niveaux 6 à 9 : **×1 à
    ×3** ; et **il y a toujours au moins une Prime à ×1** parmi les Primes proposées à un niveau,
    pour que le joueur ait toujours un combat facile possible.

## 2. Constat (simulation de référence, deck de départ, 30 combats par flotte)

Le deck de départ inflige **environ 12 dégâts par tour** (Pat le Pirate, 50 PV, tombe en 4,1 tours).

| Ennemi | PV | Dégâts par tour | Tours pour le tuer | « Menace » (dégâts × tours) | PV du principal perdus, seul |
|---|---|---|---|---|---|
| Pat le Pirate | 50 | 5 | 4,2 | 21 | 2,1 |
| **Le nettoyeur** | 25 | **14** (7 ×2) | 2,1 | **29** | 5,9 |
| Petit Jean | 100 (+ bouclier 6, un tour sur deux) | 2 | **9 et plus** | 18 | 0,4 |
| Le puzzle | 50 | 5 sur **chaque** module | 4,2 | 21 par module | 3,8 |
| Miroir | 50 | 2, + Renvoi 5 | 4,2 | 8, + renvoi | 2,4 |
| Boss (2 cases) | 150 (+ bouclier 10, un tour sur trois) | 5 sur chaque module, +2 tous les 3 tours | 12,5 | — | 53 (sur 60) |

- **Hors norme** : Le nettoyeur frappe presque 3 fois plus fort que les autres ; c'est lui qui fait
  perdre presque toutes les paires (Nettoyeur + Puzzle : 53 % de victoires, 51 PV perdus).
  Petit Jean dure plus de deux fois la cible de 3 à 4 tours (Petit Jean + Petit Jean : 19 tours).
- **Le Lanceur de missiles (20 PV) est détruit dans 38 % des combats**, au tour 5 en moyenne.
- **Les paires font 8 à 50 PV de dégâts** au principal avec un deck de départ : bien au-dessus de
  l'ordre de grandeur d'une dizaine de PV.

## 3. Proposition : les PV et les dégâts (valeurs inventées)

### 3.1 Principe : des ennemis « de base » plus faibles, et un coefficient qui monte

Aujourd'hui, le coefficient de difficulté existe dans le moteur mais vaut 1 partout (combat.md
§13.1.4). Proposition :

- **Revoir les valeurs de base** de chaque ennemi pour qu'elles décrivent un ennemi **facile**,
  conçu pour être affronté **à deux** au niveau 2. Tous les ennemis ont à peu près la même
  « menace » : un combat contre deux d'entre eux coûte **2 à 4 PV** au principal avec un deck de
  départ, en jouant aussi un peu de défense.
- **La difficulté vient du coefficient**, qui multiplie PV et dégâts. Le joueur la voit avant de
  choisir.

Calcul pour une paire (dégâts subis avant les boucliers) : le premier ennemi vit `t1` tours, le
second `t1 + t2` ; dégâts ≈ `d1 × t1 + d2 × (t1 + t2)`. Avec 25 PV et 2 à 3 dégâts par tour chacun :
environ `3 × 2 + 3 × 4 = 18` dégâts, dont le Bouclier (4 par carte) et Protéger le vaisseau (6)
absorbent la moitié ou plus.

### 3.2 Ennemis existants, valeurs de base proposées

| Ennemi | PV (avant → proposé) | Cycle proposé | Rôle |
|---|---|---|---|
| Pat le Pirate | 50 → **25** | Attaque **3** (+1 / 3 tours), le plus proche | Frappeur simple |
| Le nettoyeur | 25 → **10** | Attaque **3 ×2**, le plus proche, chaque tour (**décision utilisateur, 2026-11-28** : « fragile mais dangereux ») | Le plus dangereux, mais il meurt en un tour : à viser en premier |
| Petit Jean | 100 → **45** | ① Attaque **1** (fixe, décision 23) + Bouclier **4** sur lui-même ② Attaque **1** | Tank |
| Le puzzle | 50 → **25** | Attaque **2**, tous les modules | Zone |
| Miroir | 50 → **25** | Attaque **1** (fixe) + Renvoi **3**, **+1 tous les 3 tours** (décision 23), sur un allié avant | Punition |
| Boss des pirates | 150 | inchangé, sa difficulté passe par son coefficient (§4) | Boss |

### 3.3 Modules du joueur

**Décision utilisateur (2026-11-28) : inchangés pour l'instant**, principal 60 PV et Lanceur 20 PV.
L'agent proposait le Lanceur à 30 PV (détruit dans 38 % des combats de la simulation de référence) ;
la simulation des nouveaux ennemis dira si c'est encore nécessaire.

### 3.4 Arrondi du coefficient

Le moteur arrondit à l'**inférieur** (combat.md §13.1.4) : avec des valeurs de base petites, un
petit coefficient ne change rien (3 dégâts × 1,3 = 3,9 → 3). **Décision utilisateur (2026-11-28)** :
on garde cet arrondi et on ne tire que des **coefficients ronds**, par pas de 0,5 (×1, ×1,5, ×2…) :
3 × 1,5 = 4,5 → 4.

## 4. Proposition : composition des Primes et difficulté

### 4.1 Ce que voit le joueur ✱

Chaque Prime proposée au choix du niveau affiche (**décision utilisateur, 2026-11-28**) :

- une **petite tête de mort par ennemi** (une grosse, plus tard, pour un ennemi sur 2 cases) ;
- une **barre de difficulté** : vide pour le coefficient ×1, pleine pour ×5, remplie en proportion
  entre les deux (×2 remplit un quart de la barre, ×3 la moitié) ;
- **rien d'autre** : ni la description de la Prime, ni le coefficient écrit (décision 24).

La flotte (nombre d'ennemis et coefficient) est donc tirée **au moment des propositions**, et non
plus au début du combat. Il faut une icône de tête de mort (petite et grosse) : à dessiner, comme
les icônes des cartes.

### 4.2 Tirage proposé

**Décision utilisateur (2026-11-28)** : le nombre d'ennemis et le coefficient sont tirés
**indépendamment** (la variante d'un « budget » partagé entre les ennemis est écartée). Fourchettes
proposées, avec les maxima **décidés par l'utilisateur (2026-11-28) : ×2 jusqu'au niveau 5, ×3 jusqu'au
niveau 9** :

| Niveaux | Ennemis | Coefficient tiré entre |
|---|---|---|
| 2 à 5 | 1 ou 2 (une chance sur deux) | ×1, ×1,5 ou **×2** |
| 6 à 9 | 1, 2 ou 3 | **×1** à **×3** (décision 28) |

Parmi les Primes proposées à un niveau, **il y en a toujours une à ×1** (décision 28).
| 10 (Boss) | le Boss seul | ×1 (ses valeurs actuelles) |
| après 10 | à définir | jusqu'à ×5 |

### 4.3 Récompense selon la difficulté ✱

**Décision utilisateur (2026-11-28)** : l'Argent gagné monte avec le **coefficient** et le **nombre
d'ennemis**. Aujourd'hui, une victoire rapporte 5 € par ennemi détruit (parcours.md §2.1), donc le
nombre d'ennemis compte déjà. **Décision utilisateur : 5 € × ennemis détruits ×
coefficient**, arrondi (2 ennemis à ×1,5 : 15 € ; 3 ennemis à ×3 : 45 €).

La **rareté des cartes** offertes ne dépend pas de la difficulté du combat mais du **niveau du
vaisseau** (amélioration des modules, parcours.md §2.2). **Pour plus tard** : une petite chance
d'obtenir une carte Rare même avec un module de niveau 1.

## 5. Idées de nouveaux ennemis

Chacun doit demander au joueur **une réponse différente**, pas seulement plus de PV. Valeurs de
base (coefficient 1) inventées. ✱ = mécanique qui n'existe pas encore dans le moteur.

### 5.1 Avec les mécaniques qui existent déjà

| Nom | PV | Cycle | Ce que doit faire le joueur |
|---|---|---|---|
| **La Mèche** (horloge, **décision 22**) | 15 | Attaque **1**, **+2 à chaque tour** | Le tuer vite : 1, 3, 5, 7… |
| **Le Gros Canon** (1 case, **décisions 22 et 23**) | 20 | ① Bouclier 6 sur lui-même ② rien ✱ ③ Attaque, le plus proche : dégâts **10, +1 par tour** (12 au premier tir) ; puis le cycle recommence | Le tuer avant son tir, ou se protéger au bon tour |

✱ **Étape « rien » du Gros Canon** : le moteur refuse aujourd'hui une étape sans effet (chaque
étape doit avoir au moins un effet). Il faut l'autoriser, avec une intention du genre « Se
prépare ». Petit changement.

### 5.2 Avec une nouvelle mécanique ✱

| Nom | PV | Cycle | Mécanique ✱ | Ce que doit faire le joueur |
|---|---|---|---|---|
| **Le Tireur d'élite** | 20 | Attaque 3 **sur le module principal**, chaque tour (**décision 18** ; +1 / 3 tours comme les autres : proposition) | Cible « principal » (nouvelle cible d'attaque) | Protéger le principal, dont les PV durent toute la partie |
| **L'Incendiaire** | 20 | Incendie **2** sur le module le plus proche, chaque tour, **+1 / 3 tours** (**décision 20**) | Incendie posé par un ennemi sur un module (nouvel effet ennemi) ; le statut Incendie existe déjà sur les modules et passe par leur bouclier | Garder du bouclier sur le module visé, ou le tuer vite : l'Incendie s'accumule |
| **Le Mécano** | 25 | Répare **5** l'allié qui a perdu le plus de PV (lui-même compris), chaque tour, +1 / 3 tours ; n'attaque pas (**décision 21**) | Réparation par un ennemi, et cible « allié le plus abîmé » | Le viser en premier : seul, il est inoffensif mais long à tuer |
| **Le Brouilleur** | 20 | ① −1 électricité au prochain tour du joueur ② Attaque 1 | Électricité du joueur | Jouer plus petit, ou le tuer d'abord |
| **Le Saboteur** | 20 | **Verrouillage 2** sur le module le plus proche, chaque tour, **+1 / 3 tours** (**décision 19**) | Verrouillage **sur un module** : aujourd'hui il ne se pose que sur un ennemi, et ne compte que les coups de cartes. Sur un module, il compterait les **coups des ennemis** | Le miroir de la mécanique du joueur : protéger le module marqué, tuer le Saboteur dans une paire |
| **Le Kamikaze** | 15 | Attaque 1 ; **à sa destruction**, 6 dégâts au module le plus proche | Effet à la destruction | Choisir quand le tuer (bouclier d'abord) |
| **La Ruche** | 30 | ① Fait apparaître un **drone** (8 PV, Attaque 1) dans une case libre ② Attaque 1 | Invocation | La tuer avant que les drones s'accumulent |
| **Le Voleur** | 20 | Défausse **une carte** de la main du joueur au hasard | Cartes du joueur | Jouer ses meilleures cartes d'abord |

### 5.3 Boss

Le Boss des pirates reste seul. Plusieurs boss tirés au sort sont prévus (combat.md §13.4) : idées
à venir.

## 6. Questions pour l'utilisateur

1. ~~Ennemis de base plus faibles et coefficient qui monte (§3.1)~~ **Tranché** : oui (décision 8).
2. ~~Valeurs de base du §3.2~~ **Tranché** : point de départ accepté, à vérifier par simulation
   (décisions 9 et 10).
3. ~~Lanceur à 30 PV~~ **Tranché** : PV des modules inchangés pour l'instant (décision 11).
4. ~~Tirage (§4.2)~~ **Tranché** : indépendants, barre de difficulté et têtes de mort (décision 12).
   Fourchettes : maxima décidés (décision 16), à vérifier par simulation.
5. ~~Récompense~~ **Tranché** : plus d'Argent (décisions 13 et 17).
6. ~~Ce qu'on voit au choix~~ **Tranché** : des têtes de mort et une barre, pas les ennemis eux-mêmes
   (décision 12, interprétation de l'agent à confirmer).
7. ~~Nouveaux ennemis (§5)~~ **Tranché** : premier lot de 6 ennemis, valeurs et comportements
   décidés (décisions 14, 18 à 22).
8. ~~Arrondi du coefficient~~ **Tranché** : coefficients ronds, par pas de 0,5 (décision 15).

### Points encore ouverts

9. **Le Boss** : il reste à ×1 avec ses valeurs actuelles (150 PV). Faut-il le revoir avec les
   nouvelles valeurs de base, et prévoir d'autres boss ?
10. **Après le niveau 10** : nombre d'ennemis et coefficients (jusqu'à ×5), à définir.
11. **Rareté des cartes selon le niveau du vaisseau**, avec une petite chance de Rare au niveau 1 :
    pour plus tard (décision 13).

## 7. Mise en œuvre proposée (rien n'est codé)

1. **Lot A, valeurs et tirage** (**codé le 2026-11-28**, valeurs de `proposition-ennemis.json`
   reportées dans `config/ennemis.json` pour les 5 ennemis existants) : nouvelles valeurs de base des 5 ennemis (§3.2) ; flotte tirée au
   moment des propositions (nombre d'ennemis et coefficient, §4.2) ; Argent × coefficient (§4.3) ;
   affichage des têtes de mort et de la barre au choix du niveau, sur PC et sur le web (icône de
   tête de mort à dessiner).
2. **Simulation** (accord de l'utilisateur avant de la lancer) : vérifier l'ordre de grandeur
   d'une dizaine de PV par combat facile avec un deck de départ, et les fourchettes de coefficient.
3. **Lots B et C : mécaniques codées le 2026-11-28** (étape vide, cible principal, Incendie et
   Verrouillage posés sur un module, réparation d'un allié, combat.md §13.2.2), avec leurs textes
   d'intention sur PC et web, et testées avec les 6 ennemis figés dans `tests/donnees/`. **Les 6
   ennemis sont dans le jeu** (`config/ennemis.json`) depuis le 2026-11-28, avec leurs images
   (planche Gemini `generation-images/nouveaux-ennemis.png`, prompt :
   [generation-images/prompt-ennemis.md](generation-images/prompt-ennemis.md)) ; ils sont tirés au
   sort dans les Primes comme les autres.
   **Lot B, nouveaux ennemis sans mécanique nouvelle** : la Mèche ; le Gros Canon avec l'étape
   « rien ». Images à dessiner.
4. **Lot C, nouveaux ennemis à mécanique nouvelle** : Tireur d'élite (cible principal), Saboteur
   (Verrouillage sur un module), Incendiaire (Incendie posé par un ennemi), Mécano (réparation
   d'un allié). Images à dessiner. Puis une nouvelle simulation.
