# RPG RuneQuest — Tour par tour

Un RPG en Python au tour par tour inspiré des classes et règles de **RuneQuest** (Chaosium).

## Versions

- **`rpg_runequest.py`** — version texte (terminal)
- **`rpg_gui.py`** — version graphique (tkinter, inclus dans Python)

## Fonctionnalités

- Création de personnage avec les classes RuneQuest (Guerrier, Voyou, Prêtre, Mage, etc.)
- Système de caractéristiques (FOR, CON, SIZ, DEX, INT, POW, CHA)
- Combats au tour par tour **interactifs** : à chaque tour, choisissez votre action
  parmi vos compétences (attaque avec chaque arme, sorts, défensive +20 Esquive)
  et votre cible ; les ennemis ripostent automatiquement
- Magie RuneQuest (sortilèges, points de magie)
- Compétences et jets de dés (D100)
- **Système de progression** :
  - Gain d'XP en vainquant des ennemis (50 XP par ennemi)
  - Montée de niveau tous les 100 XP × niveau : **caractéristiques inchangées**, PV/MP restaurés
  - À chaque niveau, le joueur **choisit une compétence à améliorer de +1D6** (plafond 100%)
  - Amélioration automatique des compétences après un jet réussi : D100 ≤ moitié de la valeur → +1D4 (règle BRP, plafond 100%)
- Sauvegarde des parties (inclut niveau et XP)

## Bestiaire

6 types de monstres avec statistiques fixes et récompenses d'XP variables :
Gobelin, Loup géant, Squelette, Orc, Troll, Dragonnet (lanceur de sorts).

## Donjons

Explorez des donjons générés aléatoirement (5 salles) :
- Salles de **combat** contre 1 à 3 monstres du bestiaire
- Salles **trésor** : XP, potion de soins, armure ou élixir de magie
- Salles **piège** : jet d'Esquive pour les désamorcer (échec = 1D6 dégâts)
- **Boss final** : Troll ou Dragonnet
- Mort = fin de l'aventure ; fuir = abandon du donjon

## Installation

```bash
# Version texte
python3 rpg_runequest.py

# Version graphique
python3 rpg_gui.py
```

## Licence

Projet éducatif — RuneQuest est une marque de Chaosium Inc.
