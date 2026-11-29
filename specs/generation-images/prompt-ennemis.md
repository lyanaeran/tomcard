# Prompt Gemini : images des nouveaux ennemis

*Document de travail, hors numérotation (cf. [specs.md](../specs.md)). Préparé le 2026-11-28 pour
les 6 nouveaux ennemis de [refonte-ennemis.md](../refonte-ennemis.md) (décisions 14 à 23). Les
images seront découpées, détourées (fond magenta) et rangées dans `assets/ennemis/` par l'agent.*

**À joindre comme modèles** : `assets/ennemis/pat_le_pirate.png`, `assets/ennemis/le_nettoyeur.png`
et `assets/ennemis/petit_jean.png`.

> Tu vas dessiner **six nouveaux ennemis** pour **Space Fight**, un jeu de cartes et de stratégie
> au tour par tour, sur PC et téléphone, où le joueur pilote un vaisseau spatial fait de modules
> contre des pirates de l'espace. Je te joins trois ennemis du jeu : **respecte exactement leur
> style**.
>
> ### 1. Le style
>
> - Chaque ennemi est un **petit vaisseau-personnage** : un engin spatial qui a une personnalité
>   (un visage, un accessoire, une forme qui raconte ce qu'il fait), comme les modèles joints.
> - Dessin animé, **contours noirs épais**, couleurs vives, métal gris anthracite avec rivets, rendu
>   lisse et brillant (pas de texture de pinceau).
> - Chaque vaisseau **regarde vers la gauche** (vers le joueur) ; ses réacteurs sont à droite.
> - **Lisible en petit** : silhouette simple et franche, reconnaissable à 80 pixels de large.
>
> ### 2. Le format (très important)
>
> - **Une seule image de 1536 × 1024 pixels**, en **grille de 3 colonnes × 2 rangées** de cases
>   **carrées** de 512 × 512, dans l'ordre du tableau (case 1 en haut à gauche, puis de gauche à
>   droite, rangée par rangée).
> - Chaque ennemi est **centré** dans sa case et en occupe environ 80 %, sans dépasser.
> - **Fond magenta uni (#FF00FF)** dans toutes les cases, sans trait entre elles, sans ombre au sol.
>   N'utilise **pas** de magenta pur dans les ennemis eux-mêmes.
> - **Aucun texte, aucune lettre, aucun chiffre, aucun nom sous les dessins.**
>
> ### 3. Les ennemis
>
> | Case | Nom | Ce qu'il fait en jeu | Idée de dessin |
> |---|---|---|---|
> | 1 | **La Mèche** | Frappe de plus en plus fort à chaque tour, comme une bombe qui va exploser | Un petit vaisseau rond comme une bombe de dessin animé, une **mèche allumée** qui crépite sur le dessus, l'air nerveux ; noir et rouge, étincelles jaunes |
> | 2 | **Le Gros Canon** | Se protège, se prépare, puis tire un énorme coup | Un petit vaisseau trapu presque entièrement fait d'un **canon géant** pointé vers la gauche, une lueur orange qui se charge au fond du canon ; gris et orange |
> | 3 | **Le Tireur d'élite** | Vise toujours le module principal du joueur | Un vaisseau fin et allongé avec un **long canon de précision** et une **lunette de visée** qui brille en rouge ; air concentré, un œil plissé ; vert sombre et noir |
> | 4 | **Le Saboteur** | Pose des marques de ciblage sur les modules du joueur | Un vaisseau furtif avec des **bras mécaniques** qui tiennent des **cibles magnétiques magenta rosé** prêtes à être collées ; air sournois, un masque de bandit ; violet et gris |
> | 5 | **L'Incendiaire** | Met le feu aux modules du joueur | Un vaisseau en forme de **réservoir rond** avec un **lance-flammes** à l'avant qui crache une petite flamme, des taches de suie ; rouge, orange et métal noirci |
> | 6 | **Le Mécano** | Répare les autres pirates | Un vaisseau utilitaire avec une **grosse clé à molette** et un **bras soudeur** qui fait des étincelles, une croix verte sur le flanc ; jaune chantier et vert |
>
> ### 4. Rappel
>
> Une image de 1536 × 1024, grille 3 × 2 de cases carrées, fond magenta uni, un ennemi centré par
> case qui regarde vers la gauche, **aucun texte**, même style que les images jointes.

## Après Gemini

L'agent découpe la planche, rend le fond magenta transparent, range les images dans
`assets/ennemis/` (`la_meche.png`, `le_gros_canon.png`, `le_tireur_d_elite.png`,
`le_saboteur.png`, `l_incendiaire.png`, `le_mecano.png`) et les branche aux ennemis de
`config/ennemis.json`.
