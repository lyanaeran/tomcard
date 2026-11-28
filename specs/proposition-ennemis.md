# Proposition de refonte des ennemis — tableau généré

> **Fichier généré automatiquement à partir de `specs/proposition-ennemis.json`, ne pas le modifier
> à la main** : modifier le JSON, puis `python -m outils.tableau_proposition_ennemis`.
> Explications et décisions : [refonte-ennemis.md](refonte-ennemis.md). **Rien n'est codé** : le
> jeu utilise toujours `config/ennemis.json`.
>
> Valeurs de base (coefficient ×1), puis augmentation et rythme (« +1 / 3 tours » : +1 aux tours 4,
> 7, 10…). Cycle : une étape par tour ennemi, retour à la première après la dernière. ✱ :
> mécanique qui n'existe pas encore dans le moteur. Les colonnes ×1,5 et ×2 donnent les PV et les
> valeurs du tour 1 avec ce coefficient (arrondi à l'inférieur).

12 ennemis, dont 6 nouveaux.

| État | Nom | Cases | Fuit | PV | Valeurs | Cycle d'actions | Tours 1 à 6 | ×1,5 (tour 1) | ×2 (tour 1) | Avant | Mécanique nouvelle ✱ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| modifié | Pat le Pirate | 1 | — | 25 | degats 3 (+1 / 3 tours) | 1. Attaque {degats}, le plus proche | degats : 3, 3, 3, 4, 4, 4 | 37 PV, degats 4 | 50 PV, degats 6 | 50 PV, dégâts 5 | — |
| modifié | Le nettoyeur | 1 | — | 10 | degats 3 (+1 / 3 tours) | 1. Attaque {degats} ×2, le plus proche | degats : 3, 3, 3, 4, 4, 4 | 15 PV, degats 4 | 20 PV, degats 6 | 25 PV, dégâts 7 ×2 | — |
| modifié | Petit Jean | 1 | oui | 45 | degats 1<br>bouclier 4 | 1. Attaque {degats}, le plus proche + Bouclier {bouclier}, soi-même<br>2. Attaque {degats}, le plus proche | degats : 1, 1, 1, 1, 1, 1<br>bouclier : 4, 4, 4, 4, 4, 4 | 67 PV, degats 1, bouclier 6 | 90 PV, degats 2, bouclier 8 | 100 PV, dégâts 2, bouclier 6 | — |
| modifié | Le puzzle | 1 | — | 25 | degats 2 (+1 / 3 tours) | 1. Attaque {degats}, tous les modules | degats : 2, 2, 2, 3, 3, 3 | 37 PV, degats 3 | 50 PV, degats 4 | 50 PV, dégâts 5 | — |
| modifié | Miroir | 1 | — | 25 | degats 1<br>renvoi 2 (+1 / 3 tours) | 1. Attaque {degats}, le plus proche + Renvoi {renvoi}, un allié avant, sinon arrière | degats : 1, 1, 1, 1, 1, 1<br>renvoi : 2, 2, 2, 3, 3, 3 | 37 PV, degats 1, renvoi 3 | 50 PV, degats 2, renvoi 4 | 50 PV, dégâts 2, renvoi 5 | — |
| inchangé | Le Boss des pirates | 2 | — | 150 | degats 5 (+2 / 3 tours)<br>bouclier 10 | 1. Attaque {degats}, tous les modules<br>2. Attaque {degats}, tous les modules<br>3. Attaque {degats}, tous les modules + Bouclier {bouclier}, soi-même | degats : 5, 5, 5, 7, 7, 7<br>bouclier : 10, 10, 10, 10, 10, 10 | 225 PV, degats 7, bouclier 15 | 300 PV, degats 10, bouclier 20 | — | — |
| **nouveau** | La Mèche | 1 | — | 15 | degats 1 (+2 / tour) | 1. Attaque {degats}, le plus proche | degats : 1, 3, 5, 7, 9, 11 | 22 PV, degats 1 | 30 PV, degats 2 | — | — |
| **nouveau** | Le Gros Canon | 1 | — | 20 | degats 10 (+1 / tour)<br>bouclier 6 | 1. Bouclier {bouclier}, soi-même<br>2. se prépare (rien) ✱<br>3. Attaque {degats}, le plus proche | degats : 10, 11, 12, 13, 14, 15<br>bouclier : 6, 6, 6, 6, 6, 6 | 30 PV, degats 15, bouclier 9 | 40 PV, degats 20, bouclier 12 | — | Étape sans effet (« se prépare ») |
| **nouveau** | Le Tireur d'élite | 1 | — | 20 | degats 3 (+1 / 3 tours) | 1. Attaque {degats}, le module principal ✱ | degats : 3, 3, 3, 4, 4, 4 | 30 PV, degats 4 | 40 PV, degats 6 | — | Attaque sur le module principal |
| **nouveau** | Le Saboteur | 1 | — | 20 | verrouillage 2 (+1 / 3 tours) | 1. Verrouillage ✱ {verrouillage}, le plus proche | verrouillage : 2, 2, 2, 3, 3, 3 | 30 PV, verrouillage 3 | 40 PV, verrouillage 4 | — | Verrouillage posé sur un module (les coups des ennemis font + Verrouillage) |
| **nouveau** | L'Incendiaire | 1 | — | 20 | incendie 2 (+1 / 3 tours) | 1. Incendie ✱ {incendie}, le plus proche | incendie : 2, 2, 2, 3, 3, 3 | 30 PV, incendie 3 | 40 PV, incendie 4 | — | Incendie posé par un ennemi sur un module |
| **nouveau** | Le Mécano | 1 | oui | 25 | reparation 5 (+1 / 3 tours) | 1. Répare ✱ {reparation}, l'allié le plus abîmé ✱ | reparation : 5, 5, 5, 6, 6, 6 | 37 PV, reparation 7 | 50 PV, reparation 10 | — | Réparation d'un allié, cible « allié le plus abîmé » |
