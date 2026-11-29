# Ennemis (refonte) — tableau généré

> **Fichier généré automatiquement à partir de `config/ennemis.json`, ne pas le modifier à la
> main** : toute modification se fait dans le JSON, puis `python -m outils.tableau_ennemis`
> régénère ce tableau (un test échoue tant qu'il n'est pas à jour).
>
> Valeurs : base, puis augmentation et rythme (« +1 / 3 tours » : +1 aux tours 4, 7, 10…), avant
> coefficient de difficulté. Cycle : une étape par tour ennemi, retour à la première après la
> dernière. Fuit : l'ennemi part s'il ne reste que des ennemis qui fuient, à partir du tour 10
> (`combat.TOUR_DE_FUITE`).

12 ennemis.

| Id | Nom | Taille | Cases | Placement | Fuit | PV | Valeurs | Cycle d'actions | Tours 1 à 6 |
|---|---|---|---|---|---|---|---|---|---|
| ENM_PAT_LE_PIRATE | Pat le Pirate | S | 1 | — | — | 25 | degats 3 (+1 / 3 tours) | 1. Attaque {degats}, le plus proche | degats : 3, 3, 3, 4, 4, 4 |
| ENM_LE_NETTOYEUR | Le nettoyeur | S | 1 | PROTEGE_ARRIERE | — | 10 | degats 3 (+1 / 3 tours) | 1. Attaque {degats} ×2, le plus proche | degats : 3, 3, 3, 4, 4, 4 |
| ENM_PETIT_JEAN | Petit Jean | S | 1 | PROTECTEUR_AVANT | oui | 45 | degats 1<br>bouclier 4 | 1. Attaque {degats}, le plus proche + Bouclier {bouclier}, soi-même<br>2. Attaque {degats}, le plus proche | degats : 1, 1, 1, 1, 1, 1<br>bouclier : 4, 4, 4, 4, 4, 4 |
| ENM_LE_PUZZLE | Le puzzle | S | 1 | — | — | 25 | degats 2 (+1 / 3 tours) | 1. Attaque {degats}, tous les modules | degats : 2, 2, 2, 3, 3, 3 |
| ENM_MIROIR | Miroir | S | 1 | — | — | 25 | degats 1<br>renvoi 2 (+1 / 3 tours) | 1. Attaque {degats}, le plus proche + Renvoi {renvoi}, un allié avant, sinon arrière | degats : 1, 1, 1, 1, 1, 1<br>renvoi : 2, 2, 2, 3, 3, 3 |
| ENM_BOSS_PIRATES | Le Boss des pirates | M | 2 | — | — | 150 | degats 5 (+2 / 3 tours)<br>bouclier 10 | 1. Attaque {degats}, tous les modules<br>2. Attaque {degats}, tous les modules<br>3. Attaque {degats}, tous les modules + Bouclier {bouclier}, soi-même | degats : 5, 5, 5, 7, 7, 7<br>bouclier : 10, 10, 10, 10, 10, 10 |
| ENM_LA_MECHE | La Mèche | S | 1 | — | — | 15 | degats 1 (+2 / tour) | 1. Attaque {degats}, le plus proche | degats : 1, 3, 5, 7, 9, 11 |
| ENM_LE_GROS_CANON | Le Gros Canon | S | 1 | — | — | 20 | degats 10 (+1 / tour)<br>bouclier 6 | 1. Bouclier {bouclier}, soi-même<br>2. se prépare (rien)<br>3. Attaque {degats}, le plus proche | degats : 10, 11, 12, 13, 14, 15<br>bouclier : 6, 6, 6, 6, 6, 6 |
| ENM_LE_TIREUR_D_ELITE | Le Tireur d'élite | S | 1 | — | — | 20 | degats 3 (+1 / 3 tours) | 1. Attaque {degats}, le module principal | degats : 3, 3, 3, 4, 4, 4 |
| ENM_LE_SABOTEUR | Le Saboteur | S | 1 | — | — | 20 | verrouillage 2 (+1 / 3 tours) | 1. Verrouillage {verrouillage}, le plus proche | verrouillage : 2, 2, 2, 3, 3, 3 |
| ENM_L_INCENDIAIRE | L'Incendiaire | S | 1 | — | — | 20 | incendie 2 (+1 / 3 tours) | 1. Incendie {incendie}, le plus proche | incendie : 2, 2, 2, 3, 3, 3 |
| ENM_LE_MECANO | Le Mécano | S | 1 | — | oui | 25 | reparation 5 (+1 / 3 tours) | 1. Répare {reparation}, l'allié le plus abîmé | reparation : 5, 5, 5, 6, 6, 6 |
