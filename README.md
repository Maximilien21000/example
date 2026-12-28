# RPG RuneQuest — Tour par tour

Un RPG en Python au tour par tour inspiré des classes et règles de **RuneQuest** (Chaosium).
Jouez avec une **équipe de 3 personnages** que vous choisissez.

## Versions

- **`rpg_runequest.py`** — version texte (terminal)
- **`rpg_gui.py`** — version graphique tkinter (bibliothèque standard)
- **`rpg_qt.py`** — version graphique **Qt / PySide6** (plus moderne)
- **`rpg_qt_icons.py`** — icônes Qt dessinées avec QPainter
- **`rpg_icons.py`** — icônes tkinter dessinées sur Canvas

### Version Qt (recommandée)

```bash
pip install PySide6
python3 rpg_qt.py
```

Interface sombre avec widgets Qt, **carte de bataille** (arène en pavés, héros
à gauche, monstres à droite, icônes + barres de PV), **carte de donjon**
(pictogrammes de salles), onglets de fiche d'équipe et dialogues de level up.

## Fonctionnalités

- Création de personnage avec les classes RuneQuest (Guerrier, Voyou, Prêtre, Mage, etc.)
- Système de caractéristiques (FOR, CON, SIZ, DEX, INT, POW, CHA)
- **Équipe de 3 personnages** créés par le joueur (Guerrier, Prêtre, Mage...
  pour couvrir les soins et la magie)
- Combats au tour par tour **interactifs** : à chaque round, **chaque héros vivant
  choisit son action** parmi ses compétences (attaque avec chaque arme, sorts,
  défensive +20 Esquive) et sa cible — les sorts de soins peuvent cibler n'importe
  quel allié ; les ennemis ripostent ensuite (cibles aléatoires)
- Magie RuneQuest (sortilèges, points de magie)
- Compétences et jets de dés (D100)
- **Système de progression** :
  - Gain d'XP en vainquant des ennemis (50 XP par ennemi)
  - Montée de niveau tous les 100 XP × niveau : **caractéristiques inchangées**, PV/MP restaurés
  - À chaque niveau, le joueur **choisit une compétence à améliorer de +1D6** (plafond 100%)
  - Amélioration automatique des compétences après un jet réussi : D100 ≤ moitié de la valeur → +1D4 (règle BRP, plafond 100%)
- Sauvegarde des parties (inclut niveau et XP)

## Interface graphique

- **Carte de bataille** : arène en pavés de donjon, héros à gauche, monstres à
  droite, chacun représenté par son **icône** (classe ou monstre) avec barre de PV
  ; une croix rouge marque les combattants à terre
- **Carte de donjon** : bandeau des salles avec pictogrammes (épées croisées,
  coffre, piège, couronne de boss) et position courante surlignée
- Icônes également sur les cartes de combattants et la fiche d'équipe

## Bestiaire

7 types de monstres avec statistiques de base et récompenses d'XP variables :
Gobelin, Loup géant, Squelette, Orc, Troll, Dragonnet, **Dragon**.

**Les monstres s'adaptent au niveau de votre équipe** : PV, compétences,
protection, dégâts et XP augmentent avec le niveau des héros.

**Progression dans les donjons** : les salles suivent une courbe de difficulty —
début : Gobelins et Loups géants ; milieu : Squelettes et Orcs ; fin : Trolls et
Dragonnets. Le **boss final** est un Troll (niveau 1-2), un Dragonnet ou Troll
(niveau 3-4), ou un **Dragon** (niveau 5+).

## Équipement

Les coffres de donjon peuvent contenir des **armes et armures** à équiper :
- Epée large, Hache de guerre, Dague empoisonnée, Masse du tonnerre, Arc long,
  Lance de dragon
- Cotte de mailles, Armure de plates, Bouclier massif, Cape d'ombres,
  Armure draconique
- Équipez les objets depuis la **fiche du personnage** (onglet avec inventaire
  et bouton « Équiper » en Qt ; menu dédié en version texte)
- L'arme équipée est utilisée au combat ; l'armure équipée augmente la
  protection totale. L'équipement est sauvegardé avec le personnage.

## Donjons

Explorez des donjons générés aléatoirement (5 salles) :
- Salles de **combat** contre 1 à 3 monstres du bestiaire
- Salles **trésor** : équipement à équiper, XP, potion de soins, ou élixir de magie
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
