#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RPG RuneQuest — Interface graphique Qt (PySide6)
Équipe de 3 personnages, carte de bataille et carte de donjon avec icônes.
Lancez avec: python3 rpg_qt.py
Nécessite: pip install PySide6
"""
from __future__ import annotations


import sys
import random

try:
    from PySide6.QtWidgets import (
        QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
        QLabel, QPushButton, QComboBox, QTabWidget, QFormLayout, QGroupBox,
        QLineEdit, QMessageBox, QStackedWidget, QPlainTextEdit, QDialog,
        QDialogButtonBox, QListWidget, QListWidgetItem, QSizePolicy,
    )
    from PySide6.QtCore import Qt, QRectF, QPointF
    from PySide6.QtGui import (QPainter, QColor, QPen, QFont, QPolygonF,
                               QLinearGradient)
except ImportError:
    sys.exit("PySide6 est requis : installez-le avec `pip install PySide6`.")

from rpg_runequest import (
    Classes, MODIFICATEURS_CLASSE, BESTIAIRE, Personnage, Equipe,
    Combat, Donjon, creer_personnage, creer_monstre,
    ouvrir_coffre, defuser_piege, types_monstres_pour_niveau,
    ENVIRONNEMENTS, sauvegarde_auto, charger_auto, label_effet,
    TYPE_COMBAT, TYPE_TREASURE, TYPE_PIEGE, TYPE_BOSS,
)
from rpg_qt_icons import peindre_iconne, icone_pour_personnage
from rpg_qt_sounds import SoundManager


COULEURS = {
    "fond": "#1a1a2e", "panneau": "#16213e", "texte": "#eaeaea",
    "accent": "#e94560", "vert": "#2ecc71", "rouge": "#e74c3c", "or": "#f1c40f",
}

STYLESHEET = f"""
QMainWindow, QDialog {{ background: {COULEURS['fond']}; }}
QWidget {{ color: {COULEURS['texte']}; font-family: 'Segoe UI'; font-size: 10pt; }}
QGroupBox {{ border: 1px solid #3a2f4a; border-radius: 6px; margin-top: 8px;
             padding-top: 8px; font-weight: bold; color: {COULEURS['or']}; }}
QGroupBox::title {{ suborigin: margin; left: 8px; padding: 0 4px; }}
QPushButton {{ background: #2a3a5a; border: 1px solid #4a5a7a; border-radius: 4px;
               padding: 6px 14px; }}
QPushButton:hover {{ background: #3a4a6a; }}
QPushButton#danger {{ color: {COULEURS['rouge']}; }}
QLineEdit, QComboBox {{ background: {COULEURS['fond']}; border: 1px solid #3a2f4a;
                        border-radius: 4px; padding: 4px; }}
QTabWidget::pane {{ border: 1px solid #3a2f4a; }}
QTabBar::tab {{ background: {COULEURS['panneau']}; padding: 6px 12px; }}
QTabBar::tab:selected {{ background: #2a3a5a; color: {COULEURS['or']}; }}
QPlainTextEdit {{ background: {COULEURS['fond']}; border: 1px solid #3a2f4a;
                  font-family: 'Consolas'; font-size: 9pt; color: {COULEURS['texte']}; }}
QListWidget, QListView, QTreeView, QTableView, QAbstractItemView {{
    background: {COULEURS['fond']}; color: {COULEURS['texte']};
    border: 1px solid #3a2f4a; }}
QListWidget::item, QListView::item {{ color: {COULEURS['texte']}; padding: 3px; }}
QListWidget::item:selected, QListView::item:selected {{
    background: #2a3a5a; color: {COULEURS['or']}; }}
QComboBox QAbstractItemView {{ background: {COULEURS['panneau']};
    color: {COULEURS['texte']}; selection-background-color: #2a3a5a; }}
QToolTip {{ background: {COULEURS['panneau']}; color: {COULEURS['texte']};
    border: 1px solid #3a2f4a; }}
QLabel#titre {{ font-size: 20pt; font-weight: bold; color: {COULEURS['accent']}; }}
QLabel#header {{ font-size: 12pt; font-weight: bold; color: {COULEURS['or']}; }}
"""


# ============================================================================
# WIDGETS CUSTOM : icônes, carte de bataille, carte de donjon
# ============================================================================

class IconWidget(QWidget):
    """Widget affichant l'icône d'un personnage ou d'un monstre."""

    def __init__(self, nom: str = "", taille: int = 56, parent=None):
        super().__init__(parent)
        self.nom = nom
        self.taille = taille
        self.setFixedSize(taille, taille)

    def set_nom(self, nom: str):
        self.nom = nom
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        peindre_iconne(p, self.nom, QRectF(0, 0, self.width(), self.height()))


class BattleWidget(QWidget):
    """Carte de bataille : arène thématisée selon l'environnement
    (forêt, cave, grotte, salle), héros à gauche, monstres à droite."""

    THEMES = {
        "foret": {"fond": "#16230f", "pave": "#2d4a22", "motif": "#3a5a2a",
                  "accent": "#6a9a4a", "sep": "#4a6a3a"},
        "cave": {"fond": "#1a140e", "pave": "#3a2f24", "motif": "#4a3f30",
                 "accent": "#8a6a4a", "sep": "#5a4a38"},
        "grotte": {"fond": "#14141c", "pave": "#2a2a32", "motif": "#3a3a44",
                   "accent": "#6a6a7a", "sep": "#4a4a58"},
        "salle": {"fond": "#2a2138", "pave": "#2a2138", "motif": "#3a2f4a",
                  "accent": "#4a3f5a", "sep": "#4a3f5a"},
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self.equipe: list[Personnage] = []
        self.ennemis: list[Personnage] = []
        self.theme = "salle"
        self.setMinimumHeight(200)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def set_combattants(self, equipe, ennemis):
        self.equipe = equipe
        self.ennemis = ennemis
        self.update()

    def set_theme(self, theme: str):
        if theme in self.THEMES:
            self.theme = theme
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        theme = self.THEMES[self.theme]
        # Dégradé de fond pour plus de profondeur
        grad = QLinearGradient(0, 0, 0, h)
        grad.setColorAt(0, QColor(theme["fond"]).lighter(140))
        grad.setColorAt(0.6, QColor(theme["fond"]))
        grad.setColorAt(1, QColor(theme["fond"]).darker(130))
        p.fillRect(self.rect(), grad)
        self._dessiner_decor(p, w, h, theme)
        # Pavés de sol
        p.setPen(QPen(QColor(theme["motif"]), 1))
        for row in range(0, h, 34):
            offset = 36 if (row // 34) % 2 else 0
            for col in range(-72, w, 72):
                p.drawRect(QRectF(col + offset, row, 68, 30))
        p.setPen(QPen(QColor(theme["sep"]), 2))
        p.drawLine(QPointF(w / 2, 8), QPointF(w / 2, h - 8))
        self._placers(p, self.equipe, "hero", w, h)
        self._placers(p, self.ennemis, "monstre", w, h)

    def _dessiner_decor(self, p: QPainter, w: int, h: int, theme: dict):
        """Motifs d'environnement : arbres (forêt), stalactites (grotte),
        roches (cave), torches (salle)."""
        motif = QColor(theme["motif"])
        if self.theme == "foret":
            # Silhouettes d'arbres le long des bords
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(motif)
            for x in range(20, w, 90):
                for base_y in (h - 10, 30):
                    p.drawPolygon(QPolygonF([
                        QPointF(x, base_y - 60), QPointF(x - 22, base_y),
                        QPointF(x + 22, base_y)]))
                    p.drawPolygon(QPolygonF([
                        QPointF(x, base_y - 40), QPointF(x - 16, base_y + 10),
                        QPointF(x + 16, base_y + 10)]))
        elif self.theme == "grotte":
            # Stalactites en haut et stalagmites en bas
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(motif)
            for x in range(30, w, 70):
                p.drawPolygon(QPolygonF([
                    QPointF(x - 14, 0), QPointF(x + 14, 0),
                    QPointF(x, 30 + (x * 7) % 25)]))
                p.drawPolygon(QPolygonF([
                    QPointF(x - 12, h), QPointF(x + 12, h),
                    QPointF(x, h - 24 - (x * 5) % 20)]))
        elif self.theme == "cave":
            # Arêtes de roche diagonales
            p.setPen(QPen(motif, 3))
            for x in range(-50, w, 120):
                p.drawLine(QPointF(x, h), QPointF(x + 60, h - 50))
                p.drawLine(QPointF(x + 30, 0), QPointF(x + 80, 40))
        else:  # salle : torches sur les murs latéraux
            for y in range(40, h - 20, 90):
                for x in (14, w - 14):
                    p.setPen(QPen(QColor("#6a4a2a"), 4))
                    p.drawLine(QPointF(x, y + 10), QPointF(x, y - 6))
                    p.setPen(Qt.PenStyle.NoPen)
                    p.setBrush(QColor("#f39c12"))
                    p.drawEllipse(QRectF(x - 5, y - 18, 10, 14))
                    p.setBrush(QColor("#f1c40f"))
                    p.drawEllipse(QRectF(x - 2, y - 14, 4, 8))

    def _placers(self, p: QPainter, liste, cote: str, w: int, h: int):
        n = len(liste)
        if n == 0:
            return
        pas = min(64, h / n)
        marge = (h - pas * n) / 2
        hero_cote = cote == "hero"
        mode = "normal" if pas >= 40 else ("compact" if pas >= 28 else "mini")
        for i, pers in enumerate(liste):
            mort = pers.PV <= 0
            if mode == "normal":
                taille = min(40, int(pas * 0.6))
                bloc_h = max(taille, 36)
            elif mode == "compact":
                taille = min(40, int(pas * 0.6))
                bloc_h = max(taille, 26)
            else:
                taille = max(8, min(24, int(pas * 0.6)))
                bloc_h = max(taille, 12)
            cellule_haut = marge + i * pas
            haut = cellule_haut + (pas - bloc_h) / 2
            y = haut + taille / 2
            if hero_cote:
                x_ic, x_tx = 46, 74
                align = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop
                align_right = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop
            else:
                x_ic, x_tx = w - 46, w - 74
                align = Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop
                align_right = Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop
            peindre_iconne(p, icone_pour_personnage(pers),
                           QRectF(x_ic - taille / 2, haut, taille, taille))
            if mort:
                r = max(6, taille / 2 - 4)
                p.setPen(QPen(QColor(COULEURS["rouge"]), 3))
                p.drawLine(QPointF(x_ic - r, y - r), QPointF(x_ic + r, y + r))
                p.drawLine(QPointF(x_ic - r, y + r), QPointF(x_ic + r, y - r))
            couleur = COULEURS["rouge"] if cote == "monstre" else COULEURS["vert"]
            if mort:
                couleur = "#888888"
            # Nom
            p.setPen(QColor(couleur))
            font = QFont("Segoe UI", 9, QFont.Weight.Bold)
            p.setFont(font)
            zone_nom = QRectF(x_tx if hero_cote else x_tx - 200, haut, 200, 14)
            p.drawText(zone_nom, align, pers.nom)
            if mode == "mini":
                continue
            by = haut + 16
            if mort:
                p.setPen(QColor(COULEURS["rouge"]))
                p.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
                p.drawText(QRectF(x_tx if hero_cote else x_tx - 200, by, 200, 12),
                           align, "À TERRE")
                continue
            # Barre de PV
            bw = 80
            ratio = max(0, pers.PV) / pers.PV_max
            x0 = x_tx if hero_cote else x_tx - bw
            p.setPen(QPen(QColor("#555566"), 1))
            p.setBrush(QColor("#1a1a2e"))
            p.drawRect(QRectF(x0, by, bw, 7))
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(COULEURS["vert"] if hero_cote else COULEURS["rouge"]))
            p.drawRect(QRectF(x0 + 1, by + 1, (bw - 2) * ratio, 5))
            if mode == "normal":
                p.setPen(QColor(COULEURS["texte"]))
                p.setFont(QFont("Segoe UI", 8))
                p.drawText(QRectF(x_tx if hero_cote else x_tx - 200, by + 10, 200, 12),
                           align_right, f"{pers.PV}/{pers.PV_max} PV  MP {pers.MP}")


class DungeonMapWidget(QWidget):
    """Bandeau des salles du donjon avec pictogrammes et position courante."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.donjon: Donjon | None = None
        self.setFixedHeight(64)

    def set_donjon(self, donjon: Donjon):
        self.donjon = donjon
        self.update()

    def paintEvent(self, event):
        if not self.donjon:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), QColor(COULEURS["fond"]))
        salles = self.donjon.salles
        n = len(salles)
        w = self.width()
        pas = w / (n + 1)
        y = 32
        for i, s in enumerate(salles):
            x = pas * (i + 1)
            courante = i == self.donjon.index
            faite = i < self.donjon.index
            couleur = COULEURS["or"] if courante else (
                COULEURS["vert"] if faite else "#555566")
            rayon = 15 if courante else 11
            if i < n - 1:
                p.setPen(QPen(QColor("#555566"), 2))
                p.drawLine(QPointF(x + rayon, y), QPointF(pas * (i + 2) - rayon, y))
            p.setPen(QPen(QColor("#1a1a2e"), 2))
            p.setBrush(QColor(couleur))
            p.drawEllipse(QRectF(x - rayon, y - rayon, 2 * rayon, 2 * rayon))
            self._icone_salle(p, s.type, x, y, 8 if courante else 6,
                              "#1a1a2e" if courante else COULEURS["texte"])
        p.setPen(QColor(COULEURS["texte"]))
        p.setFont(QFont("Segoe UI", 9))
        p.drawText(QRectF(8, 4, 200, 16), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop,
                   f"Salle {self.donjon.index + 1}/{n}")

    def _icone_salle(self, p: QPainter, type_salle: str, x: float, y: float,
                     r: float, couleur: str):
        p.setPen(QPen(QColor(couleur), 2))
        p.setBrush(Qt.BrushStyle.NoBrush)
        if type_salle == TYPE_COMBAT:
            p.drawLine(QPointF(x - r, y - r), QPointF(x + r, y + r))
            p.drawLine(QPointF(x - r, y + r), QPointF(x + r, y - r))
        elif type_salle == TYPE_TREASURE:
            p.drawRect(QRectF(x - r, y - r / 2, 2 * r, 1.5 * r))
            p.drawLine(QPointF(x - r, y - r / 2), QPointF(x + r, y - r / 2))
        elif type_salle == TYPE_PIEGE:
            poly = QPolygonF([QPointF(x, y - r), QPointF(x - r, y + r),
                              QPointF(x + r, y + r)])
            p.drawPolygon(poly)
            p.drawText(QRectF(x - 4, y - 2, 8, 10), Qt.AlignmentFlag.AlignCenter, "!")
        else:  # boss : couronne
            poly = QPolygonF([
                QPointF(x - r, y + r / 2), QPointF(x - r, y - r / 2),
                QPointF(x - r / 2, y), QPointF(x, y - r),
                QPointF(x + r / 2, y), QPointF(x + r, y - r / 2),
                QPointF(x + r, y + r / 2)])
            p.drawPolygon(poly)


# ============================================================================
# FENÊTRE PRINCIPALE
# ============================================================================

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("RPG RuneQuest — Équipe de 3 (Qt)")
        self.resize(960, 700)

        self.equipe = Equipe()
        self.ennemis: list[Personnage] = []
        self.combat: Combat | None = None
        self.donjon: Donjon | None = None
        self.donjon_combat = False
        self.heros_a_jouer: list[Personnage] = []
        self._actions_courantes = []
        self._cibles_courantes = []
        self.son = SoundManager()

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        self._page_creation()
        self._page_fiche()
        self._page_combat()
        self._page_donjon()
        self.stack.setCurrentWidget(self.page_creation)
        # Reprise automatique de la partie sauvegardée
        reprise = charger_auto()
        if reprise is not None and reprise.membres:
            self.equipe = reprise
            self._montrer_fiche()

    # ------------------------------------------------------------------
    # CRÉATION DE L'ÉQUIPE
    # ------------------------------------------------------------------
    def _page_creation(self):
        self.page_creation = QWidget()
        lay = QVBoxLayout(self.page_creation)
        lay.setContentsMargins(30, 20, 30, 20)

        titre = QLabel("RPG RUNEQUEST")
        titre.setObjectName("titre")
        titre.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(titre)
        sous = QLabel("Formez votre équipe de 3 aventuriers")
        sous.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(sous)

        classes = list(MODIFICATEURS_CLASSE.keys())
        suggestions = [Classes.GUERRIER, Classes.PRETRE, Classes.MAGE]
        self.ents_nom: list[QLineEdit] = []
        self.cbs_classe: list[QComboBox] = []
        for i in range(3):
            groupe = QGroupBox(f"Membre {i + 1}")
            form = QFormLayout(groupe)
            ent = QLineEdit(f"Aventurier{i + 1}")
            cb = QComboBox()
            cb.addItems(classes)
            cb.setCurrentText(suggestions[i])
            form.addRow("Nom :", ent)
            form.addRow("Classe :", cb)
            lay.addWidget(groupe)
            self.ents_nom.append(ent)
            self.cbs_classe.append(cb)

        btn = QPushButton("Former l'équipe !")
        btn.clicked.connect(self._former_equipe)
        lay.addWidget(btn)
        lay.addStretch()
        self.stack.addWidget(self.page_creation)

    def _former_equipe(self):
        membres = []
        for i in range(3):
            nom = self.ents_nom[i].text().strip() or f"Aventurier{i + 1}"
            membres.append(creer_personnage(nom, self.cbs_classe[i].currentText()))
        self.equipe = Equipe(membres=membres)
        self._montrer_fiche()

    # ------------------------------------------------------------------
    # FICHE D'ÉQUIPE
    # ------------------------------------------------------------------
    def _page_fiche(self):
        self.page_fiche = QWidget()
        lay = QVBoxLayout(self.page_fiche)
        titre = QLabel("Votre équipe")
        titre.setObjectName("titre")
        lay.addWidget(titre)
        self.tabs_fiche = QTabWidget()
        lay.addWidget(self.tabs_fiche)
        boutons = QHBoxLayout()
        b_combat = QPushButton("⚔ Combat rapide")
        b_combat.clicked.connect(self._combat_rapide)
        b_donjon = QPushButton("🗝 Explorer un donjon")
        b_donjon.clicked.connect(self._lancer_donjon)
        b_rejouer = QPushButton("Rejouer")
        b_rejouer.clicked.connect(self._montrer_creation)
        boutons.addWidget(b_combat)
        boutons.addWidget(b_donjon)
        boutons.addWidget(b_rejouer)
        lay.addLayout(boutons)
        self.stack.addWidget(self.page_fiche)

    def _montrer_creation(self):
        self.stack.setCurrentWidget(self.page_creation)

    def _montrer_fiche(self):
        self.donjon = None
        self.donjon_combat = False
        while self.tabs_fiche.count():
            self.tabs_fiche.removeTab(0)
        for m in self.equipe.membres:
            onglet = self._onglet_membre(m)
            self.tabs_fiche.addTab(onglet, f"{m.nom} ({m.classe})")
        self.tabs_fiche.addTab(self._onglet_inventaire(), "🎒 Inventaire équipe")
        self.stack.setCurrentWidget(self.page_fiche)
        self._autosauvegarder()

    def _onglet_membre(self, p: Personnage) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        haut = QHBoxLayout()
        icone = IconWidget(icone_pour_personnage(p), 56)
        haut.addWidget(icone)
        infos = QVBoxLayout()
        l_nom = QLabel(f"{p.nom} — Niveau {p.niveau}")
        l_nom.setObjectName("header")
        infos.addWidget(l_nom)
        infos.addWidget(QLabel(f"XP : {p.xp}/{p.seuil_niveau()}"))
        infos.addWidget(QLabel(
            f"FOR:{p.FOR} CON:{p.CON} SIZ:{p.SIZ} DEX:{p.DEX} "
            f"INT:{p.INT} POW:{p.POW} CHA:{p.CHA}"))
        infos.addWidget(QLabel(
            f"PV : {p.PV}/{p.PV_max}   MP : {p.MP}/{p.MP_max}"))
        lbl_eq = QLabel(
            f"Arme : {p.arme_active().nom} ({p.arme_active().degats})   "
            f"Protection : {p.protection_totale()}   "
            f"Esquive : +{p.bonus_esquive_total()}")
        lbl_eq.setObjectName("header")
        infos.addWidget(lbl_eq)
        haut.addLayout(infos)
        lay.addLayout(haut)
        liste = QListWidget()
        for nom, val in sorted(p.competences.items()):
            liste.addItem(QListWidgetItem(f"{nom} : {val}%"))
        lay.addWidget(liste)
        armes = ", ".join(f"{a.nom} ({a.degats})" for a in p.armes)
        lay.addWidget(QLabel(f"Armes : {armes}"))
        if p.sortileges:
            sorts = ", ".join(f"{s.nom} (MP {s.cout_pow})" for s in p.sortileges)
            lay.addWidget(QLabel(f"Sortilèges : {sorts}"))
        # Rappel des objets équipés (l'inventaire commun est dans son onglet)
        eq_textes = []
        if p.arme_eq is not None:
            eq_textes.append(f"Arme : {p.arme_eq.nom}")
        if p.armure_eq is not None:
            eq_textes.append(f"Armure : {p.armure_eq.nom}")
        if p.gant_eq is not None:
            eq_textes.append(f"Gants : {p.gant_eq.nom}")
        if eq_textes:
            lbl = QLabel("Équipé : " + " | ".join(eq_textes))
            lbl.setObjectName("header")
            lay.addWidget(lbl)
        return w

    def _onglet_inventaire(self) -> QWidget:
        """Onglet de l'inventaire COMMUN à toute l'équipe."""
        w = QWidget()
        lay = QVBoxLayout(w)
        lbl = QLabel("Inventaire commun — les objets trouvés par toute l'équipe "
                     "sont partagés. Choisissez le membre qui equipped.")
        lbl.setWordWrap(True)
        lay.addWidget(lbl)
        # Récapitulatif PV/MP de l'équipe pour voir les régénérations
        recapitulatif = "   ".join(
            f"{m.nom} : {m.PV}/{m.PV_max} PV, {m.MP}/{m.MP_max} MP"
            for m in self.equipe.membres)
        lbl_stats = QLabel(recapitulatif)
        lbl_stats.setObjectName("header")
        lay.addWidget(lbl_stats)
        self.liste_inventaire = QListWidget()
        for eq in self.equipe.inventaire:
            self.liste_inventaire.addItem(
                QListWidgetItem(self._desc_obj(eq)))
        if self.equipe.inventaire:
            self.liste_inventaire.setCurrentRow(0)
        lay.addWidget(self.liste_inventaire)
        sel = QHBoxLayout()
        sel.addWidget(QLabel("Pour quel membre :"))
        self.cb_membre_eq = QComboBox()
        self.cb_membre_eq.addItems(
            [f"{m.nom} ({m.classe}, FOR {m.FOR})" for m in self.equipe.membres])
        sel.addWidget(self.cb_membre_eq)
        lay.addLayout(sel)
        b_action = QPushButton("Équiper / Utiliser l'objet sélectionné")
        b_action.clicked.connect(self._action_objet_inventaire)
        lay.addWidget(b_action)
        return w

    def _desc_obj(self, eq) -> str:
        """Description d'un objet d'inventaire avec restrictions de classe."""
        if eq.type == "arme":
            detail = eq.degats
        elif eq.type == "conso":
            detail = f"{label_effet(eq)} +{eq.valeur}"
        elif eq.type == "gant":
            detail = f"+{eq.bonus_esquive} Esquive"
            if eq.protection:
                detail += f", +{eq.protection} prot."
        else:
            detail = f"+{eq.protection} prot."
            if eq.bonus_esquive:
                detail += f", +{eq.bonus_esquive} Esquive"
        return f"{eq.nom} ({eq.type}, {detail}){eq.restrictions_texte()}"

    def _action_objet_inventaire(self):
        item = self.liste_inventaire.currentItem()
        if item is None:
            QMessageBox.information(self, "Inventaire", "Sélectionnez un objet.")
            return
        idx_m = self.cb_membre_eq.currentIndex()
        if idx_m < 0 or idx_m >= len(self.equipe.membres):
            return
        membre = self.equipe.membres[idx_m]
        nom_obj = item.text().split(" (")[0]
        eq = next((e for e in self.equipe.inventaire if e.nom == nom_obj), None)
        if eq is None:
            return
        if eq.type == "conso":
            message = self.equipe.utiliser_conso(membre, nom_obj)
        else:
            message = self.equipe.equiper(membre, nom_obj)
        QMessageBox.information(self, "Inventaire", message)
        self._montrer_fiche()

    # ------------------------------------------------------------------
    # COMBAT RAPIDE
    # ------------------------------------------------------------------
    def _combat_rapide(self):
        self.donjon = None
        self.donjon_combat = False
        niveau = self.equipe.niveau_max()
        types = types_monstres_pour_niveau(niveau)
        self.ennemis = [creer_monstre(random.choice(types), niveau)
                        for _ in range(2)]
        env = random.choice(ENVIRONNEMENTS)
        self.combat = Combat(self.equipe.membres, self.ennemis,
                             inventaire=self.equipe.inventaire,
                             environnement=env)
        self.heros_a_jouer = self.combat.heroes_vivants()
        self.battle.set_theme(env)
        self.battle.set_combattants(self.equipe.membres, self.ennemis)
        self._journal_vider()
        self._log("Des monstres surgissent de l'ombre!")
        self.stack.setCurrentWidget(self.page_combat)
        self._maj_controles()

    # ------------------------------------------------------------------
    # DONJON
    # ------------------------------------------------------------------
    def _lancer_donjon(self):
        self.donjon = Donjon(self.equipe.niveau_max())
        self._montrer_donjon()

    def _page_donjon(self):
        self.page_donjon = QWidget()
        lay = QVBoxLayout(self.page_donjon)
        self.map_donjon = DungeonMapWidget()
        lay.addWidget(self.map_donjon)
        self.lbl_salle = QLabel()
        self.lbl_salle.setObjectName("header")
        lay.addWidget(self.lbl_salle)
        self.journal_donjon = QPlainTextEdit()
        self.journal_donjon.setReadOnly(True)
        lay.addWidget(self.journal_donjon)
        self.boutons_donjon = QHBoxLayout()
        lay.addLayout(self.boutons_donjon)
        self.stack.addWidget(self.page_donjon)

    def _montrer_donjon(self):
        if self.donjon.termine():
            QMessageBox.information(self, "Donjon terminé",
                                    "🎉 DONJON TERMINÉ!\nVotre équipe en ressort vivante et plus forte!")
            self._montrer_fiche()
            return
        salle = self.donjon.salle_courante()
        self.map_donjon.set_donjon(self.donjon)
        self.lbl_salle.setText(
            f"Donjon — Salle {self.donjon.index + 1}/{len(self.donjon.salles)} — {salle.description}")
        self.journal_donjon.clear()
        # Reconstruire les boutons d'action
        while self.boutons_donjon.count():
            item = self.boutons_donjon.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        if salle.type in (TYPE_COMBAT, TYPE_BOSS):
            self.ennemis = salle.monstres
            self.combat = Combat(self.equipe.membres, self.ennemis,
                                 inventaire=self.equipe.inventaire)
            self.donjon_combat = True
            b = QPushButton("⚔ Affronter!")
            b.clicked.connect(self._combat_donjon)
            self.boutons_donjon.addWidget(b)
            self._log_donjon("Des monstres vous attaquent!")
        elif salle.type == TYPE_TREASURE:
            b = QPushButton("🎁 Ouvrir le coffre")
            b.clicked.connect(lambda: self._salle_simple(ouvrir_coffre))
            self.boutons_donjon.addWidget(b)
        elif salle.type == TYPE_PIEGE:
            b = QPushButton("💣 Désamorcer le piège")
            b.clicked.connect(lambda: self._salle_simple(defuser_piege))
            self.boutons_donjon.addWidget(b)
        b_fuir = QPushButton("🏃 Quitter le donjon")
        b_fuir.setObjectName("danger")
        b_fuir.clicked.connect(self._montrer_fiche)
        self.boutons_donjon.addWidget(b_fuir)
        self.boutons_donjon.addStretch()
        self.stack.setCurrentWidget(self.page_donjon)

    def _combat_donjon(self):
        self.heros_a_jouer = self.combat.heroes_vivants()
        salle = self.donjon.salle_courante() if self.donjon else None
        env = salle.environnement if salle else "salle"
        self.combat.environnement = env
        self.battle.set_theme(env)
        self.battle.set_combattants(self.equipe.membres, self.ennemis)
        self._journal_vider()
        self.stack.setCurrentWidget(self.page_combat)
        self._maj_controles()

    def _salle_simple(self, fonction):
        if self.equipe.est_terminee():
            self._montrer_fiche()
            return
        if fonction is ouvrir_coffre:
            self._log_donjon(fonction(self.equipe, self.donjon.salle_courante()))
        else:
            self._log_donjon(fonction(self.equipe.premier_vivant()))
        if self.equipe.est_terminee():
            QMessageBox.information(self, "Fin", "Votre équipe est à terre... FIN.")
            self._montrer_fiche()
            return
        for h in self.equipe.membres:
            self._choisir_amelioration(h)
        self.donjon.avancer()
        self._autosauvegarder()
        self._montrer_donjon()

    def _log_donjon(self, message: str):
        self.journal_donjon.appendPlainText(message)

    # ------------------------------------------------------------------
    # ÉCRAN DE COMBAT
    # ------------------------------------------------------------------
    def _page_combat(self):
        self.page_combat = QWidget()
        lay = QVBoxLayout(self.page_combat)
        self.lbl_titre_combat = QLabel("Combat — Équipe de 3")
        self.lbl_titre_combat.setObjectName("titre")
        lay.addWidget(self.lbl_titre_combat)
        self.map_combat = DungeonMapWidget()
        lay.addWidget(self.map_combat)
        self.battle = BattleWidget()
        lay.addWidget(self.battle)
        self.journal = QPlainTextEdit()
        self.journal.setReadOnly(True)
        self.journal.setMaximumHeight(140)
        lay.addWidget(self.journal)

        groupe = QGroupBox("Votre action")
        grille = QGridLayout(groupe)
        self.lbl_hero_actif = QLabel()
        self.lbl_hero_actif.setObjectName("header")
        grille.addWidget(self.lbl_hero_actif, 0, 0, 1, 3)
        b_sons = QPushButton("🔊 Sons")
        b_sons.clicked.connect(self._basculer_sons)
        grille.addWidget(b_sons, 0, 3)
        grille.addWidget(QLabel("Action :"), 1, 0)
        self.cb_action = QComboBox()
        self.cb_action.currentIndexChanged.connect(self._maj_cibles)
        grille.addWidget(self.cb_action, 1, 1, 1, 2)
        grille.addWidget(QLabel("Cible :"), 2, 0)
        self.cb_cible = QComboBox()
        grille.addWidget(self.cb_cible, 2, 1)
        b_jouer = QPushButton("▶ Jouer")
        b_jouer.clicked.connect(self._jouer_tour)
        grille.addWidget(b_jouer, 1, 3)
        b_fuir = QPushButton("🏃 Fuir")
        b_fuir.setObjectName("danger")
        b_fuir.clicked.connect(self._fuir)
        grille.addWidget(b_fuir, 2, 3)
        grille.setColumnStretch(1, 1)
        grille.setColumnStretch(2, 1)
        lay.addWidget(groupe)
        self.stack.addWidget(self.page_combat)

    def _journal_vider(self):
        self.journal.clear()
        env = self.combat.environnement if self.combat else "salle"
        if self.donjon_combat and self.donjon and not self.donjon.termine():
            self.map_combat.set_donjon(self.donjon)
            self.map_combat.show()
            self.lbl_titre_combat.setText(
                f"Combat — Donjon salle {self.donjon.index + 1}/{len(self.donjon.salles)}"
                f" ({env})")
        else:
            self.map_combat.hide()
            self.lbl_titre_combat.setText(f"Combat — {env}")

    def _log(self, message: str):
        self.journal.appendPlainText(message)

    # ------------------------------------------------------------------
    # CONTRÔLES DE COMBAT
    # ------------------------------------------------------------------
    def _maj_controles(self):
        if not self.heros_a_jouer:
            return
        hero = self.heros_a_jouer[0]
        self.lbl_hero_actif.setText(f"À vous : {hero.nom} ({hero.classe})")
        self._actions_courantes = self.combat.actions_disponibles(hero)
        self.cb_action.blockSignals(True)
        self.cb_action.clear()
        self.cb_action.addItems([a["label"] for a in self._actions_courantes])
        self.cb_action.setCurrentIndex(0)
        self.cb_action.blockSignals(False)
        self._maj_cibles()

    def _maj_cibles(self, *args):
        idx = self.cb_action.currentIndex()
        if idx < 0 or idx >= len(self._actions_courantes):
            return
        action = self._actions_courantes[idx]
        ct = action.get("cible_type")
        if ct == "ennemi":
            self._cibles_courantes = self.combat.ennemis_vivants()
        elif ct == "allié":
            self._cibles_courantes = self.combat.heroes_vivants()
        else:
            self._cibles_courantes = []
        self.cb_cible.clear()
        self.cb_cible.addItems([f"{p.nom} ({p.PV} PV)" for p in self._cibles_courantes])
        self.cb_cible.setEnabled(bool(self._cibles_courantes))
        if self._cibles_courantes:
            self.cb_cible.setCurrentIndex(0)

    def _basculer_sons(self):
        actif = self.son.basculer()
        QMessageBox.information(self, "Sons",
                                "Effets sonores activés." if actif
                                else "Effets sonores désactivés.")

    def _jouer_son_action(self, action: dict, messages: list):
        """Choisit l'effet sonore selon l'action et son résultat."""
        t = action["type"]
        if t == "attaque":
            if any("blesse" in m for m in messages):
                self.son.jouer("impact")
            else:
                self.son.jouer("rate")
        elif t == "sort":
            self.son.jouer("sort")
        elif t == "conso":
            self.son.jouer("clic")
        elif t == "defendre":
            self.son.jouer("clic")

    def _jouer_tour(self):
        if not self.combat or self.combat.est_fini() or not self.heros_a_jouer:
            return
        hero = self.heros_a_jouer[0]
        idx = self.cb_action.currentIndex()
        if idx < 0 or idx >= len(self._actions_courantes):
            return
        action = self._actions_courantes[idx]
        if not action["disponible"]:
            QMessageBox.warning(self, "Action impossible", "Ressources insuffisantes!")
            return
        cible = None
        if self._cibles_courantes:
            idx_c = self.cb_cible.currentIndex()
            cible = (self._cibles_courantes[idx_c]
                     if 0 <= idx_c < len(self._cibles_courantes)
                     else self._cibles_courantes[0])

        niveaux_avant = {id(h): h.niveau for h in self.equipe.membres}
        messages = self.combat.jouer_action_hero(hero, action, cible)
        for m in messages:
            self._log(m)
        self._jouer_son_action(action, messages)
        self.heros_a_jouer.pop(0)

        if not self.heros_a_jouer and not self.combat.est_fini():
            for m in self.combat.tour_ennemis():
                self._log(m)
            self.combat.fin_manche()
            self.heros_a_jouer = self.combat.heroes_vivants()

        self.battle.set_combattants(self.equipe.membres, self.ennemis)

        for h in self.equipe.membres:
            if h.niveau > niveaux_avant.get(id(h), h.niveau):
                self._log(f"★ {h.nom} PASSE AU NIVEAU {h.niveau}! ★")
                self.son.jouer("niveau")
                self._choisir_amelioration(h)

        if self.combat.est_fini():
            self._log("")
            self._log("=== " + self.combat.resultat() + " ===")
            if not self.combat.heroes_vivants():
                self.son.jouer("defaite")
                QMessageBox.information(self, "Défaite", "Votre équipe est à terre... FIN.")
                self._montrer_fiche()
            elif self.donjon_combat:
                self.son.jouer("victoire")
                self.donjon.avancer()
                for h in self.equipe.membres:
                    self._choisir_amelioration(h)
                self._montrer_donjon()
            else:
                self.son.jouer("victoire")
                QMessageBox.information(self, "Fin du combat", self.combat.resultat())
                self._montrer_fiche()
        else:
            self._maj_controles()
        self._autosauvegarder()

    def _fuir(self):
        if QMessageBox.question(self, "Fuite", "Voulez-vous fuir le combat?",
                                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes:
            self._montrer_fiche()

    # ------------------------------------------------------------------
    # CHOIX D'AMÉLIORATION (level up)
    # ------------------------------------------------------------------
    def _choisir_amelioration(self, hero: Personnage):
        while hero.ameliorations_en_attente > 0:
            dialog = QDialog(self)
            dialog.setWindowTitle(f"Amélioration — {hero.nom}")
            lay = QVBoxLayout(dialog)
            lbl = QLabel(f"★ {hero.nom} — Niveau {hero.niveau} ! ★\n"
                         "Choisissez une compétence à améliorer (+1D6) :")
            lbl.setObjectName("header")
            lay.addWidget(lbl)
            cb = QComboBox()
            cb.addItems(sorted(hero.competences.keys()))
            lay.addWidget(cb)
            boutons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)
            boutons.button(QDialogButtonBox.StandardButton.Ok).setText("Améliorer")
            boutons.accepted.connect(dialog.accept)
            lay.addWidget(boutons)
            if dialog.exec() != QDialog.DialogCode.Accepted:
                return
            nom = cb.currentText()
            ok, avant, apres = hero.choisir_amelioration(nom)
            if ok:
                self._log(f"★ {hero.nom} : {nom} {avant}% → {apres}% ★")
            self.battle.set_combattants(self.equipe.membres, self.ennemis)


    def _autosauvegarder(self):
        """Sauvegarde automatique de la partie en cours."""
        if self.equipe.membres:
            sauvegarde_auto(self.equipe)

    def closeEvent(self, event):
        """Sauvegarde la partie quand on quitte l'application."""
        self._autosauvegarder()
        super().closeEvent(event)


# ============================================================================
# POINT D'ENTRÉE
# ============================================================================

def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLESHEET)
    fenetre = MainWindow()
    fenetre.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
