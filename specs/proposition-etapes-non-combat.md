# Proposition : Planète commerciale et revue des étapes hors combat

*Document de travail, hors numérotation (cf. [specs.md](specs.md)). **Rien n'est codé.** Les choix
marqués « décision utilisateur » sont validés (2026-12-11) ; les autres valeurs sont des **valeurs
inventées** ou des **propositions**, à ajuster.*

## 1. Intention (décision utilisateur, 2026-12-11)

- Donner un contenu à la **Planète commerciale** (aujourd'hui un écran vide avec « J'ai terminé »,
  parcours.md §2.4 étape 9).
- En profiter pour revoir les autres étapes hors combat : **Station service** (parcours.md §2.2),
  **Aventures** (aventures.md §2.5) et leur **fréquence** au choix du niveau (parcours.md §2.3).

### 1.1 État des lieux (avant cette proposition)

| Étape | Contenu actuel | Fréquence par proposition |
|---|---|---|
| Station service | Réparer (+20 PV au principal), Améliorer (+10 PV max), Mettre à jour (palier +1), Déplacer ; **20 € chacune** | 1/30, garantie aux niveaux 5 et 9 |
| Planète commerciale | écran vide | 1/30 |
| Aventure Trois lunes | Réparer +5 PV, Améliorer gratuit, Bricoler (retire une carte) | 1/10, puis une des trois Aventures au hasard |
| Aventure Astéroïdes | Traverser (−10 PV, une carte offerte toutes raretés) ou combat contre 3 ennemis ×1 | idem |
| Aventure Police | une carte du deck tirée : Confiscation, Mettre aux normes (10 €), Détourner (une fois) | idem |

Sur une partie (niveaux 2 à 9, 22 propositions tirées), la Planète commerciale est proposée
**0,7 fois en moyenne, et au moins une fois dans 53 % des parties seulement**.

### 1.2 Repères de valeur

- **Argent** : 7 € au départ, 5 € par ennemi détruit × coefficient (parcours.md §2.1). Une Prime
  rapporte environ 10 € aux niveaux 2 à 5 et 20 € aux niveaux 6 à 9, soit **environ 100 € gagnés
  avant le Boss** (*estimation à la main, non simulée*).
- **Station** : une action = 20 €.
- **Aventure** : doit valoir à peu près une Prime en espérance (≈ 10 € + une carte), avec plus de
  variance (guide de conception des Aventures).

### 1.3 Problèmes repérés

1. **Planète commerciale vide**, et l'Argent s'accumule faute de moyen de le dépenser (déjà
   constaté par la simulation du 2026-11-07 : 29 € en moyenne en fin de partie).
2. **Trois lunes** : Améliorer, gratuit, sur le principal donne +10 PV max **et** +10 PV ; il est
   donc toujours meilleur que Réparer (+5 PV). Réparer ne sert à rien.
3. **Police avec un deck vide** : le tirage de la carte plante (a-trancher.md §9.1).
4. **Tirage relançable** : le type d'Aventure (et la carte de la Police) est tiré sans graine ;
   quitter puis reprendre ramène au choix du niveau, et on peut retomber sur une autre Aventure
   (*déduit de la lecture du code, non testé*).
5. **Mettre à jour** coûte 20 € pour le palier 3 comme pour le palier 2, alors que le palier 3
   ouvre les Légendaires.
6. **Police** : si la carte tirée est une carte de Base, la confiscation est un avantage (deck
   allégé gratuitement) ; l'Aventure n'est donc pas toujours une punition. *Constat, rien n'est
   changé.*

### 1.4 Réponses de l'utilisateur (2026-12-11)

| # | Question | Décision utilisateur |
|---|---|---|
| 1 | Que propose la Planète en plus des cartes ? | **Cartes + Recycler** (retire une carte du deck, une fois par visite) |
| 2 | Quels modules ? | Les modules que le joueur possède, **3 cartes par module**, présentées **une ligne par module** : dessin du module, son nom, puis ses 3 cartes |
| 3 | Rareté et palier | Tirage **comme en combat** (5 % Légendaire, 20 % Rare, sinon Commune) mais **sur toutes les raretés**, sans limite de palier ; un **cadenas** marque les cartes qu'on ne peut pas acheter parce que le palier du module est trop bas |
| 4 | Prix | **Commune 15 €, Rare 30 €, Légendaire 50 €** |
| 4 bis | Promotion | **Une carte par ligne en promotion, −30 %, même sous cadenas** |
| 5 | Fréquence de la Planète | **Garantie au niveau 7 et 1 chance sur 15** ailleurs |
| 6 | Trois lunes, Réparer | **+20 PV** au principal |
| 7 | Station service | **Mettre à jour : palier 2 à 20 €, palier 3 à 40 €** ; Améliorer reste à 20 € sans plafond, les autres actions sont inchangées |
| 8 | Deck vide | **Ne pas proposer la Police** quand le deck est vide ; complété par la décision 14 |
| 9 | Nouvelles Aventures | **2 ou 3 idées** dans ce document (§4), non décidées |
| 9 bis | Tirage relançable | **Tirage fixe** : type d'Aventure, carte de la Police et vitrine de la Planète tirés avec la graine de la partie et le niveau |
| 10 | Prix de Recycler | **25 €** |
| 11 | Prix en promotion | **Commune 10 €, Rare 20 €, Légendaire 35 €** |
| 12 | Rattachement d'une carte achetée | **Au module de sa ligne** |
| 13 | État de la Planète | **Sauvegardé dans la partie** (cartes vendues, Recycler utilisé) |
| 14 | Deck minimum | **5 cartes** : en dessous, Bricoler, Recycler et Confiscation sont refusés |
| 15 | Idées d'Aventures (§4) | **Les trois sont gardées** (Épave, Contrebandier, Signal de détresse) pour une conception dédiée ; valeurs encore inventées |
| 16 | Simulation | **500 parties** une fois le lot 2 codé, pour mesurer l'Argent gagné et dépensé |

## 2. Planète commerciale

### 2.1 Règles

- **Vitrine** : une **ligne par module possédé** (principal compris, jusqu'à 5 lignes), avec le
  dessin du module, son nom, puis **3 cartes** de ce module (décision utilisateur).
  - Deux exemplaires du même module ont chacun leur ligne (*proposition* : leurs paliers peuvent
    différer, parcours.md §2.2).
  - Les 3 cartes d'une ligne sont **distinctes**, tirées dans les cartes jouables non Base du
    module, rareté tirée comme en combat (5 % Légendaire, 20 % Rare, sinon Commune ;
    modules-cartes.md §6) **sans limite de palier** (décision utilisateur). Si le module n'a pas
    assez de cartes de la rareté tirée, on redescend d'un palier de rareté (même règle qu'en
    combat). S'il a moins de 3 cartes non Base, la ligne en montre moins (*proposition*).
- **Cadenas** (décision utilisateur) : une carte dont la rareté dépasse le palier du module
  (palier 1 : Communes ; palier 2 : + Rares ; palier 3 : + Légendaires) est affichée sous cadenas
  et ne peut pas être achetée. Elle montre ce qu'une mise à jour à la Station ouvrirait.
- **Prix** (décision utilisateur) : Commune 15 €, Rare 30 €, Légendaire 50 €.
- **Promotion** (décision utilisateur) : dans chaque ligne, une des 3 cartes, tirée au hasard,
  est à **−30 %**, même si elle est sous cadenas. Prix fixés (décision utilisateur) : **Commune
  10 €, Rare 20 €, Légendaire 35 €**.
- **Achat** : le joueur peut acheter autant de cartes qu'il veut, tant qu'il a l'Argent. Une carte
  achetée est **rattachée au module de sa ligne** (décision utilisateur ; remplace pour la Planète la règle provisoire « rattachée au principal »,
  modules-cartes.md §12.4) et sa place affiche « Vendu ».
- **Recycler une carte** (décision utilisateur) : retire du deck une carte choisie par le joueur,
  **une fois par visite**, pour **25 €** (décision utilisateur). Même sélection que Bricoler (Trois
  lunes) : cartes regroupées par carte et par module.
- **Deck minimum** (décision utilisateur) : Recycler est refusé (sans payer) si le deck compte
  5 cartes ou moins.
- **Sortie** : un bouton « J'ai terminé » passe au niveau suivant, comme aujourd'hui.

### 2.2 Exemples chiffrés

- **Niveau 4, principal palier 1, Lanceur palier 1, 32 €** : ligne du principal = 2 Communes
  (15 €, dont une en promo à 10 €) + 1 Rare sous cadenas ; ligne du Lanceur = 3 Communes. Le
  joueur peut prendre 2 Communes (10 + 15 = 25 €), ou une Commune et recycler une carte de Base
  (15 + 25 = 40 € : trop cher).
- **Niveau 7, Lanceur palier 2, 70 €** : une Rare du Lanceur à 30 € et une Commune à 15 € (45 €),
  ou garder l'Argent pour la Station du niveau 9 (palier 3 à 40 €).
- Une partie qui achète 2 Communes et 1 Rare dépense 60 €, soit environ 60 % de l'Argent
  d'une partie (*estimation, non simulée*).

### 2.3 Fréquence (décision utilisateur)

- **Niveau 7** : une des 3 propositions est une Planète commerciale garantie (comme la Station
  aux niveaux 5 et 9) ; le joueur garde le choix.
- **Ailleurs** : 1/30 Station service, **1/15 Planète commerciale**, 1/10 Aventure, reste
  **4/5 Prime** (au lieu de 5/6).
  Si le Tournoi est retenu ([proposition-tournoi.md](proposition-tournoi.md), 1/30 à partir du
  niveau 3), la Prime descend à **23/30** à partir de ce niveau.
- Effet : environ **2,4 Planètes proposées par partie** (1 garantie + 21 propositions libres × 1/15),
  au moins une dans toutes les parties ; un peu moins de Primes, donc un peu moins d'Argent et de
  cartes gagnés (*non simulé*).

### 2.4 Présentation (proposition, à valider à l'écran)

- Lignes empilées verticalement, comme les autres écrans du parcours ; à gauche la carte du module
  (image de module + nom), à droite ses 3 cartes au même rendu qu'en combat, avec le prix sous
  chaque carte, le prix barré et le nouveau prix pour la promo, une icône de cadenas sur les
  cartes verrouillées.
- Le bouton « Recycler une carte » et « J'ai terminé » en bas ; la barre latérale (Argent, Deck,
  Vaisseau) reste affichée.
- **5 lignes ne tiennent pas sur un iPhone** : *proposition* : défilement vertical sur le web, et
  cartes réduites sur PC. À vérifier une fois le premier écran fait.
- Images à fournir : fond de la Planète, icône de cadenas, icône « Recycler ».

## 3. Revue des autres étapes

### 3.1 Station service

- **Mettre à jour** : palier 1 → 2 coûte **20 €**, palier 2 → 3 coûte **40 €** (décision
  utilisateur). L'écran affiche le prix du prochain palier du module sélectionné.
- Réparer, Améliorer, Déplacer : inchangés (20 €). Améliorer reste sans plafond (a-trancher.md
  §9.1 : tranché, décision utilisateur).

### 3.2 Aventure Trois lunes

- **Réparer le vaisseau : +20 PV** au principal, plafonné à ses PV max (décision utilisateur ;
  `PV_REPARATION_VAISSEAU` passe de 5 à 20). Il devient le bon choix quand le principal est blessé
  de plus de 10 PV.

### 3.3 Aventure Police

- **Deck vide** : la Police n'est **pas tirée** (décision utilisateur) ; le tirage de l'Aventure
  se fait alors entre Trois lunes et Astéroïdes. Avec le deck minimum (§3.5), ce cas ne devrait
  plus arriver : la règle reste comme garde-fou.
- **Deck de 5 cartes ou moins** : Confiscation est refusée ; restent Mettre aux normes et
  Détourner l'attention (*proposition* : si Mettre aux normes est aussi impossible faute
  d'Argent, un bouton « Continuer » laisse partir sans rien perdre).
- Rien d'autre ne change.

### 3.4 Tirage fixe (décision utilisateur)

- Le **type d'Aventure**, la **carte de la Police** (et celle de « Détourner ») et la **vitrine
  de la Planète** sont tirés avec la graine de la partie et le niveau (`aleatoire_pour_niveau`,
  parcours.md §2.4), avec un suffixe propre à chaque tirage pour qu'ils soient indépendants.
  Quitter puis reprendre redonne le même résultat.
- **Ce qui a été fait à la Planète du niveau courant est sauvegardé dans la partie** (cartes
  vendues, Recycler utilisé ; décision utilisateur) : une reprise ne remet pas en vente une carte
  achetée ni le Recycler.

### 3.5 Deck minimum (décision utilisateur, 2026-12-11)

- Le deck ne peut pas descendre **sous 5 cartes** (une main pleine) : Bricoler (Trois lunes),
  Confiscation (Police) et Recycler (Planète) sont refusés sans effet ni paiement quand le deck
  compte 5 cartes ou moins. L'écran grise le choix d'après la réponse du gameplay
  (`DECK_MINIMUM = 5`, `ResultatAchat.DECK_MINIMUM` ou équivalent).

## 4. Idées de nouvelles Aventures

Les trois idées sont **gardées pour une conception dédiée** (décision utilisateur, 2026-12-11) ;
leurs choix et valeurs restent des **propositions** (valeurs inventées). ✱ = mécanique qui n'existe pas encore dans le moteur.

**Épave à la dérive** — « Une épave silencieuse dérive devant vous. Les soutes ont l'air intactes…
les systèmes de défense aussi, peut-être. »

| Choix | Résultat | Espérance |
|---|---|---|
| Fouiller l'épave | 50 % : une carte Rare d'un module équipé, rattachée à ce module ; sinon −8 PV au principal | ½ Rare, −4 PV |
| Récupérer la ferraille | +12 € | +12 € |

**Contrebandier** — « Un cargo sans immatriculation se met à couple. Son capitaine a de la
marchandise… pas tout à fait légale. »

| Choix | Résultat | Espérance |
|---|---|---|
| Acheter sa marchandise | 35 € : une carte Légendaire d'un module équipé, **même au-dessus du palier** | −35 €, +1 Légendaire |
| Le dénoncer | +15 € de récompense | +15 € |
| Le dépouiller | combat contre 2 ennemis ×1,5, puis la fin de combat d'une Prime | ≈ 15 € + 1 carte, PV perdus |

**Signal de détresse** — « Un vaisseau en panne appelle à l'aide. Le secourir prendra du temps et
de l'énergie. »

| Choix | Résultat | Espérance |
|---|---|---|
| Porter secours | le **prochain combat** commence avec +1 électricité au premier tour ✱, et +10 € | +10 €, un premier tour plus fort |
| Siphonner son carburant | +20 €, mais −5 PV max au principal | +20 €, −5 PV max |

Contrôle : aucun choix ne domine les autres dans ces tableaux (chacun perd quelque chose : PV,
Argent, ou un gain plus faible). Le bonus ✱ du Signal de détresse demande de garder un effet
d'une étape à l'autre dans la partie : non évalué.

## 5. Implémentation proposée

### 5.1 Code (dans `src/gameplay/`, PC et web n'affichent que le résultat)

- `parcours.py` : `PROBABILITE_PLANETE_COMMERCIALE = 1/15`, niveau 7 avec Planète garantie (même
  mécanisme que la Station aux niveaux 5 et 9) ; `tirer_type_aventure` reçoit le générateur du
  niveau et la partie (exclut la Police si le deck est vide).
- Nouveau `planete.py` (à ajouter à `FICHIERS_A_MONTER` dans `src/web/app.js`) :
  - `tirer_vitrine(partie, cartes, aleatoire) -> list[LigneVitrine]` (module, 3 offres : carte,
    prix, promo, cadenas) ;
  - `acheter_carte(partie, etat, ligne, index) -> ResultatAchat` (`OK`, `ARGENT_INSUFFISANT`,
    `VERROUILLEE`, `DEJA_VENDUE`), même principe que `ResultatStation` : l'écran affiche la raison,
    ne revérifie rien ;
  - `recycler_carte(partie, etat, carte_possedee) -> ResultatAchat` ;
  - `EtatPlanete` (vitrine, cartes vendues, recyclage utilisé), **sauvegardé dans `Partie`** pour le
    niveau courant (contrairement à `EtatAventurePolice`, jamais persisté).
- `partie.py` : coût de Mettre à jour selon le palier (`COUTS_MISE_A_JOUR = {2: 20, 3: 40}`),
  `PV_REPARATION_VAISSEAU = 20`.
- `deroulement.py` : `Ecran.PLANETE_COMMERCIALE` ouvre le nouvel écran au lieu de l'écran
  générique.

### 5.2 Affichage

- PC : `src/ui/ecran_planete_commerciale.py` (remplace l'écran générique pour cette étape).
- Web : `src/web/bridge.py` (`vitrine_planete_web`, `acheter_carte_planete_web`,
  `recycler_carte_planete_web`) et `src/web/app.js`.
- Station : prix affiché selon le palier du module sélectionné.

### 5.3 Tests

- Vitrine : 3 cartes distinctes par module, cadenas selon le palier, une promo par ligne, même
  vitrine pour la même graine et le même niveau.
- Achat : Argent débité, carte rattachée au module de la ligne, refus sans payer (cadenas, Argent,
  déjà vendue) ; Recycler une seule fois.
- Fréquences : Planète au niveau 7 ; Police jamais tirée avec un deck vide ; même Aventure après
  reprise.
- Station : palier 3 à 40 € ; Trois lunes : +20 PV.
- Deck minimum : Bricoler, Confiscation et Recycler refusés à 5 cartes.

### 5.4 Ordre de réalisation (une PR par lot)

| Lot | Contenu |
|---|---|
| 1 | Valeurs et règles simples : Mettre à jour 20/40 €, Trois lunes +20 PV, deck minimum de 5 cartes, Police exclue si deck vide, tirage fixe des Aventures (`pytest` + vérification PC et web des écrans touchés) |
| 2 | Planète, partie gameplay : vitrine, achat, Recycler, fréquences (`pytest`), puis simulation de 500 parties (Argent gagné et dépensé ; la politique de simulation doit apprendre à acheter) |
| 3 | Planète, écrans PC et web, images (cadenas, Recycler, fond) |
| 4 | Nouvelles Aventures (Épave, Contrebandier, Signal de détresse), après leur conception dédiée |

## 6. Questions ouvertes

Aucune pour la Planète et la revue des étapes (toutes tranchées le 2026-12-11). Restent à
concevoir : les trois nouvelles Aventures (§4), dans une proposition dédiée.
