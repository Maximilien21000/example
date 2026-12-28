# RPG RuneQuest — Tour par tour

Un RPG en Python au tour par tour inspiré des classes et règles de **RuneQuest** (Chaosium).
Jouez avec une **équipe de 3 personnages** que vous choisissez.

## Versions

- **`rpg_runequest.py`** — version texte (terminal)
- **`rpg_gui.py`** — version graphique tkinter (bibliothèque standard)
- **`rpg_qt.py`** — version graphique **Qt / PySide6** (plus moderne)
- **`rpg_qt_icons.py`** — icônes Qt dessinées avec QPainter
- **`rpg_qt_sounds.py`** — effets sonores procéduraux (WAV générés au premier
  lancement avec la bibliothèque standard, lus via QSoundEffect)
- **`rpg_icons.py`** — icônes tkinter dessinées sur Canvas
- **`web/`** — version **web** (React + FastAPI, architecture Option A)

### Version Qt (recommandée)

```bash
pip install PySide6
python3 rpg_qt.py
```

Interface sombre avec widgets Qt, **carte de bataille** (arène en pavés, héros
à gauche, monstres à droite, icônes + barres de PV), **carte de donjon**
(pictogrammes de salles), onglets de fiche d'équipe et dialogues de level up.

### Thèmes d'environnement et sons (Qt)

- **Carte de bataille thématisée selon l'environnement** du combat :
  - 🌲 **Forêt** : silhouettes d'arbres, sol verdoyant
  - 🕳️ **Grotte** : stalactites et stalagmites
  - 🪨 **Cave** : arêtes de roche brunes
  - 🏛️ **Salle** : pavés de donjon avec torches murales
- Chaque salle de donjon a son environnement (thème dominant par donjon),
  les combats rapides tirent un environnement aléatoire ; le thème est
  affiché dans le titre du combat.
- **Effets sonores** générés proceduralement (aucun fichier externe) :
  impact d'arme, attaque ratée, sortilège, victoire, défaite, level up, clic.
  Bouton **🔊 Sons** dans l'écran de combat pour les activer/désactiver.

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
  **Le contenu des coffres est indiqué dans la description de la salle**
  (« Un coffre au trésor contient : Armure de plates ! »).
- **Sauvegarde automatique** : la partie (équipe + inventaire commun) est
  sauvegardée à la fermeture de l'application et après chaque action ;
  elle est **rechargée automatiquement au prochain lancement**.
- Icônes également sur les cartes de combattants et la fiche d'équipe.
- **Design enrichi** : icônes avec ombrage, contour et reflets, fond de
  bataille avec dégradé vertical.

## Bestiaire

7 types de monstres avec statistiques de base et récompenses d'XP variables :
Gobelin, Loup géant, Squelette, Orc, Troll, Dragonnet, **Dragon**.

**Les monstres s'adaptent au niveau de votre équipe** : PV, compétences,
protection, dégâts et XP augmentent avec le niveau des héros.

**Progression des monstres (par niveau d'équipe)** :
-Niveau 1-2 : Gobelins et Loups géants uniquement (combat rapide ET donjon, boss inclus)
- Niveau 3-4 : + Squelettes et Orcs
- Niveau 5-6 : + Trolls et Dragonnets
- Niveau 7+ : + Dragons
- Dans les donjons, les salles suivent aussi une courbe de difficulty interne.

**Butin des monstres** : chaque monstre vaincu peut lâcher un objet (45%)
ou un équipement (15%) — y compris en combat simple. Les objets vont dans
l'inventaire du tueur.

## Équipement

Les coffres de donjon peuvent contenir des **armes et armures** à équiper :
- Armes : Epée large, Hache de guerre, Dague empoisonnée, Masse du tonnerre,
  Arc long, Lance de dragon
- Armures : Cotte de mailles, Armure de plates, Bouclier massif,
  Cape d'ombres (+10 Esquive), Armure draconique
- **Gants** (slot dédié, bonus Esquive) : Gants de fer (+10), Gants d'ombres
  (+15), Gants de dragon (+20 Esquive, +2 protection)
- **Consommables** : Potion de soins (+6 PV), Grande potion (+12 PV),
  **Cristal de mana (+3 MP max)**, Élixir de mana (+6 MP max)
  - **Cristaux de mana** : augmentent le **nombre maximum de points de mana**
    (MP max) du lanceur, pas seulement la régénération
  - **Potions** : régénèrent les PV actuels d'un allié
  - **Utilisables EN COMBAT** : nouvelle action « Utiliser : … » dans la liste
    des actions — les potions.soignent un allié (cible alliée), les cristaux
    augmentent le MP max du lanceur. L'objet est consommé de l'inventaire commun.
  - Hors combat : utilisables depuis l'onglet inventaire.
  - Si le personnage est déjà au maximum de PV, l'objet n'est **pas**
    consommé (message explicite).
- Équipez ou utilisez les objets depuis la **fiche du personnage**
  (Qt : onglet « Inventaire équipe » ; texte : menu dédié).
- **Inventaire COMMUN à toute l'équipe** : tous les butins et trésors vont
  dans un inventaire partagé ; vous choisissez quel membre équipe chaque objet.
- **Restrictions RuneQuest par classe** : chaque objet indique ses restrictions —
  ex. Armure de plates (Guerrier/Artisan), Cape d'ombres (Voyou/Mage/Chaman),
  Gants d'ombres (Voyou/Mage), Masse du tonnerre (FOR 14+). Un membre ne peut
  équiper que les objets autorisés pour sa classe et sa force.
- L'équipement est sauvegardé avec l'équipe.

## Donjons

Explorez des donjons générés aléatoirement (5 salles) :
- Salles de **combat** contre 1 à 3 monstres du bestiaire
- Salles **trésor** : équipement à équiper, XP, potion de soins, ou élixir de magie
- Salles **piège** : jet d'Esquive pour les désamorcer (échec = 1D6 dégâts)
- **Boss final** : Troll ou Dragonnet
- Mort = fin de l'aventure ; fuir = abandon du donjon

## Version Web (React + FastAPI)

Une application web complète avec frontend **React** (Vite) et backend **FastAPI** (Python),
jeu dans le navigateur.

### Installation

```bash
# Backend
cd web/backend
pip install -r requirements.txt

# Frontend
cd web/frontend
npm install
npm run build
```

### Lancer en développement

```bash
# Terminal 1 — Backend (port 8000)
cd web/backend && uvicorn main:app --reload

# Terminal 2 — Frontend (port 5173, proxy /api vers 8000)
cd web/frontend && npm run dev
```

Ouvrez http://localhost:5173

### Lancer en production (un seul serveur)

```bash
cd web/backend && uvicorn main:app
```

FastAPI sert le build React (`frontend/dist`) et l'API sur http://localhost:8000

### Structure

```
web/
  backend/
    main.py           # API FastAPI (endpoints /api/*)
    game_service.py   # SessionJeu : encapsule le moteur rpg_runequest
    requirements.txt
  frontend/
    src/
      App.jsx         # Composant principal
      api.js          # Client API
      components/     # TeamSetup, CombatView, DungeonView, InventoryView, etc.
      styles.css      # Thème fantasy sombre
```

## Installation

```bash
# Version texte
python3 rpg_runequest.py

# Version graphique
python3 rpg_gui.py
```

## Licence

Projet éducatif — RuneQuest est une marque de Chaosium Inc.
