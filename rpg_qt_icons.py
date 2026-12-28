#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Icônes Qt (QPainter) pour les classes de personnages et les monstres.
Port de rpg_icons.py vers PySide6 — aucune image externe nécessaire.
"""
from __future__ import annotations


from PySide6.QtCore import QRectF, QPointF, Qt
from PySide6.QtGui import QPainter, QColor, QPolygonF, QPen, QFont


class IconPainter:
    """Helper de dessin : coordonnées normalisées sur une grille 64×64."""

    def __init__(self, painter: QPainter, rect: QRectF):
        self.p = painter
        self.r = rect
        self.p.setRenderHint(QPainter.RenderHint.Antialiasing)

    def X(self, u: float) -> float:
        return self.r.x() + u * self.r.width() / 64

    def Y(self, v: float) -> float:
        return self.r.y() + v * self.r.height() / 64

    def rect(self, x0, y0, x1, y1) -> QRectF:
        return QRectF(self.X(x0), self.Y(y0),
                      self.X(x1) - self.X(x0), self.Y(y1) - self.Y(y0))

    def fond(self, couleur: str):
        """Fond avec ombrage et contour pour donner du volume à l'icône."""
        base = QColor(couleur)
        # Contour externe sombre
        self.p.setPen(QPen(QColor("#0d0d18"), 2))
        self.p.setBrush(base.darker(160))
        self.p.drawEllipse(self.rect(1, 1, 63, 63))
        # Internes plus clairs : effet de volume (haut-gauche éclairé)
        self.p.setPen(Qt.PenStyle.NoPen)
        self.p.setBrush(base.lighter(125))
        self.p.drawEllipse(self.rect(5, 4, 54, 52))
        self.p.setBrush(base)
        self.p.drawEllipse(self.rect(9, 8, 46, 44))
        # Reflet lumineux en haut à gauche
        self.p.setBrush(QColor(255, 255, 255, 45))
        self.p.drawEllipse(self.rect(12, 9, 24, 16))

    def ellipse(self, x0, y0, x1, y1, fill: str, outline: str | None = None,
                width: int = 1):
        self.p.setBrush(QColor(fill))
        self.p.setPen(QPen(QColor(outline), width) if outline else Qt.PenStyle.NoPen)
        self.p.drawEllipse(self.rect(x0, y0, x1, y1))

    def rectangle(self, x0, y0, x1, y1, fill: str, outline: str | None = None,
                  width: int = 1):
        self.p.setBrush(QColor(fill))
        self.p.setPen(QPen(QColor(outline), width) if outline else Qt.PenStyle.NoPen)
        self.p.drawRect(self.rect(x0, y0, x1, y1))

    def polygon(self, points, fill: str, outline: str | None = None, width: int = 1):
        poly = QPolygonF([QPointF(self.X(a), self.Y(b)) for a, b in points])
        self.p.setBrush(QColor(fill))
        self.p.setPen(QPen(QColor(outline), width) if outline else Qt.PenStyle.NoPen)
        self.p.drawPolygon(poly)

    def ligne(self, x0, y0, x1, y1, couleur: str, width: int = 2):
        self.p.setPen(QPen(QColor(couleur), width))
        self.p.setBrush(Qt.BrushStyle.NoBrush)
        self.p.drawLine(QPointF(self.X(x0), self.Y(y0)),
                        QPointF(self.X(x1), self.Y(y1)))

    def arc(self, x0, y0, x1, y1, start: int, span: int, couleur: str, width: int = 3):
        self.p.setPen(QPen(QColor(couleur), width))
        self.p.setBrush(Qt.BrushStyle.NoBrush)
        self.p.drawArc(self.rect(x0, y0, x1, y1), start * 16, span * 16)

    def texte(self, x, y, txt: str, couleur: str, taille: int = 16, bold: bool = False):
        self.p.setPen(QColor(couleur))
        self.p.setBrush(Qt.BrushStyle.NoBrush)
        self.p.setFont(QFont("Segoe UI", taille,
                             QFont.Weight.Bold if bold else QFont.Weight.Normal))
        self.p.drawText(QPointF(self.X(x), self.Y(y)), txt)


FONDS = {
    "Guerrier": "#8e2f2f", "Voyou": "#2f5d3a", "Prêtre": "#d4af37",
    "Mage": "#5b3a8e", "Chaman": "#7a5230", "Marchand": "#b8860b",
    "Artisan": "#5a5a5a",
    "Gobelin": "#4a7a3a", "Loup géant": "#6b6b6c", "Squelette": "#3a3a3a",
    "Orc": "#3d5a2a", "Troll": "#6b4a2a", "Dragonnet": "#a03020",
    "Dragon": "#7a1a10",
}


def _yeux(g: IconPainter, x0, y0, x1, y1, iris: str = "#f1c40f",
          pupille: str = "#1a1a1a"):
    """Yeux détaillés : iris, pupille et reflet lumineux."""
    g.ellipse(x0, y0, x1, y1, iris)
    cx = (x0 + x1) / 2
    cy = (y0 + y1) / 2
    r = (x1 - x0) / 4
    g.ellipse(cx - r, cy - r, cx + r, cy + r, pupille)
    g.ellipse(cx - r * 0.9, cy - r * 0.9, cx - r * 0.1, cy - r * 0.1, "#ffffff")


def _guerrier(g: IconPainter):
    g.fond(FONDS["Guerrier"])
    # Épée : lame biseautée, garde et pomme dorées
    g.polygon([(32, 6), (28, 14), (28, 46), (36, 46), (36, 14)], "#d0d0d0")
    g.ligne(32, 8, 32, 44, "#f0f0f0", 1)
    g.rectangle(22, 42, 42, 47, "#f1c40f")
    g.ellipse(29, 47, 35, 53, "#f1c40f")
    # Casque avec visière et plume
    g.arc(12, 14, 52, 54, 0, 180, "#c0c0c0", 4)
    g.rectangle(14, 32, 50, 38, "#9a9a9a")
    g.ligne(20, 32, 20, 38, "#6a6a6a", 2)
    g.ligne(28, 32, 28, 38, "#6a6a6a", 2)
    g.ligne(36, 32, 36, 38, "#6a6a6a", 2)
    g.polygon([(32, 14), (38, 2), (44, 6), (36, 18)], "#e94560")


def _pretre(g: IconPainter):
    g.fond("#4a3a1a")
    # Croix dorée avec ombrage
    g.rectangle(28, 10, 36, 54, "#f1c40f")
    g.rectangle(30, 10, 34, 54, "#ffe680")
    g.rectangle(16, 22, 48, 30, "#f1c40f")
    g.rectangle(16, 24, 48, 28, "#ffe680")
    # Double halo
    g.arc(20, 2, 44, 14, 0, 180, "#fff3b0", 2)
    g.arc(24, 4, 40, 12, 0, 180, "#ffffff", 1)


def _mage(g: IconPainter):
    g.fond(FONDS["Mage"])
    # Chapeau pointu avec bande et boucle dorées
    g.polygon([(32, 6), (12, 40), (52, 40)], "#3a2a6e", "#8e6fd0")
    g.polygon([(32, 6), (24, 40), (40, 40)], "#4a3a8e")
    g.rectangle(10, 40, 54, 46, "#8e6fd0")
    g.rectangle(28, 40, 36, 46, "#f1c40f")
    # Étoile à cinq branches dessinée
    import math as _m
    pts = []
    for i in range(10):
        angle = -_m.pi / 2 + i * _m.pi / 5
        r = 9 if i % 2 == 0 else 4
        pts.append((32 + r * _m.cos(angle), 24 + r * _m.sin(angle)))
    g.polygon(pts, "#f1c40f")


def _voyou(g: IconPainter):
    g.fond(FONDS["Voyou"])
    # Capuche avec ombre sur le visage et yeux brillants
    g.polygon([(32, 8), (14, 46), (50, 46)], "#1e3a24", "#4a7a5a")
    g.ellipse(22, 24, 42, 44, "#0a0a0a")
    _yeux(g, 25, 30, 31, 36, "#e94560")
    _yeux(g, 33, 30, 39, 36, "#e94560")
    # Dague avec garde
    g.polygon([(46, 30), (56, 50), (52, 52), (44, 34)], "#d0d0d0")
    g.ligne(42, 32, 50, 38, "#8a6a4a", 3)


def _chaman(g: IconPainter):
    g.fond(FONDS["Chaman"])
    # Masque peint avec motifs et plumes colorées
    g.ellipse(16, 14, 48, 50, "#d4a860", "#7a5230", 2)
    g.ellipse(16, 14, 48, 30, "#e8c080")
    g.ligne(20, 38, 44, 38, "#a03020", 2)
    g.ligne(32, 34, 32, 46, "#a03020", 2)
    g.ellipse(22, 24, 30, 32, "#1a1a1a")
    g.ellipse(34, 24, 42, 32, "#1a1a1a")
    g.ellipse(24, 25, 27, 28, "#ffffff")
    g.ellipse(36, 25, 39, 28, "#ffffff")
    for dx, coul in ((20, "#e94560"), (32, "#f1c40f"), (44, "#2ecc71")):
        g.ligne(dx, 14, dx - 4, 2, coul, 2)
        g.ellipse(dx - 5, 0, dx - 3, 4, coul)


def _marchand(g: IconPainter):
    g.fond("#4a3a10")
    # Sac avec fermeture et pièces empilées
    g.rectangle(16, 26, 48, 54, "#8b6914", "#f1c40f", 2)
    g.rectangle(16, 26, 48, 32, "#a07a1a")
    g.ligne(20, 26, 26, 14, "#f1c40f", 2)
    g.ligne(44, 26, 38, 14, "#f1c40f", 2)
    g.ellipse(26, 14, 38, 20, "#f1c40f")
    g.ellipse(20, 38, 30, 48, "#f1c40f")
    g.ellipse(34, 38, 44, 48, "#ffd700")
    g.texte(24, 46, "§", "#8b6914", 10)


def _artisan(g: IconPainter):
    g.fond(FONDS["Artisan"])
    # Marteau avec tête biseautée et enclume
    g.polygon([(14, 12), (50, 12), (54, 20), (50, 26), (14, 26)], "#9a9a9a",
              "#d0d0d0")
    g.rectangle(14, 12, 50, 16, "#c0c0c0")
    g.ligne(32, 26, 32, 56, "#8b5a2a", 5)
    g.polygon([(18, 50), (46, 50), (42, 56), (22, 56)], "#5a5a5a")


def _gobelin(g: IconPainter):
    g.fond(FONDS["Gobelin"])
    # Oreilles avec intérieur
    g.polygon([(18, 26), (2, 14), (16, 40)], "#6a9a4a")
    g.polygon([(6, 18), (14, 24), (10, 32)], "#c07a7a")
    g.polygon([(46, 26), (62, 14), (48, 40)], "#6a9a4a")
    g.polygon([(58, 18), (50, 24), (54, 32)], "#c07a7a")
    # Tête avec ombrage et nez crochu
    g.ellipse(16, 16, 48, 52, "#7aba55")
    g.ellipse(20, 18, 44, 40, "#8aca65")
    g.polygon([(30, 34), (36, 40), (30, 42)], "#5a8a3a")
    _yeux(g, 21, 25, 30, 34)
    _yeux(g, 34, 25, 43, 34)
    # Dents inégales
    g.polygon([(25, 44), (28, 54), (31, 44)], "#ffffff")
    g.polygon([(33, 44), (36, 50), (39, 44)], "#ffffff")


def _loup(g: IconPainter):
    g.fond(FONDS["Loup géant"])
    # Oreilles avec intérieur rose
    g.polygon([(18, 22), (14, 4), (30, 18)], "#8a8a8a")
    g.polygon([(18, 16), (16, 8), (24, 16)], "#c07a7a")
    g.polygon([(46, 22), (50, 4), (34, 18)], "#8a8a8a")
    g.polygon([(46, 16), (48, 8), (40, 16)], "#c07a7a")
    # Tête avec ombrage
    g.ellipse(14, 16, 50, 50, "#9a9a9a")
    g.ellipse(18, 18, 46, 42, "#aaaaaa")
    # Museau avec truffe et dents
    g.polygon([(24, 38), (40, 38), (32, 56)], "#b0b0b0")
    g.ellipse(29, 48, 35, 54, "#1a1a1a")
    g.polygon([(26, 40), (28, 46), (30, 40)], "#ffffff")
    g.polygon([(34, 40), (36, 46), (38, 40)], "#ffffff")
    _yeux(g, 19, 25, 28, 32, "#9b59b6")
    _yeux(g, 36, 25, 45, 32, "#9b59b6")


def _squelette(g: IconPainter):
    g.fond(FONDS["Squelette"])
    # Crâne avec ombrage et fissure
    g.ellipse(16, 10, 48, 44, "#e8e8e8")
    g.ellipse(20, 12, 44, 36, "#f5f5f5")
    g.rectangle(24, 40, 40, 54, "#e8e8e8")
    g.ligne(38, 12, 42, 22, "#b0b0b0", 1)
    # Orbites avec lueur rouge
    g.ellipse(21, 22, 31, 34, "#1a1a1a")
    g.ellipse(33, 22, 43, 34, "#1a1a1a")
    g.ellipse(24, 26, 28, 30, "#e74c3c")
    g.ellipse(36, 26, 40, 30, "#e74c3c")
    # Nez et dents individuelles
    g.polygon([(32, 34), (29, 40), (35, 40)], "#1a1a1a")
    for dx in (25, 29, 33, 37):
        g.rectangle(dx, 44, dx + 3, 52, "#ffffff", "#1a1a1a")


def _orc(g: IconPainter):
    g.fond(FONDS["Orc"])
    # Tête massive avec ombrage et cicatrice
    g.ellipse(12, 12, 52, 52, "#4a6a32")
    g.ellipse(16, 14, 48, 44, "#5a7a3a")
    g.ligne(40, 16, 44, 30, "#8a4a4a", 2)
    # Sourcils épais et yeux luisants
    g.ligne(18, 24, 30, 28, "#1a1a1a", 3)
    g.ligne(46, 24, 34, 28, "#1a1a1a", 3)
    _yeux(g, 21, 28, 29, 35, "#e74c3c")
    _yeux(g, 35, 28, 43, 35, "#e74c3c")
    # Crocs inégaux
    g.polygon([(22, 42), (26, 58), (30, 42)], "#ffffff")
    g.polygon([(34, 42), (37, 54), (41, 42)], "#eeeeee")


def _troll(g: IconPainter):
    g.fond(FONDS["Troll"])
    # Grosse tête avec ombrage, cheveux et barbe touffue
    g.ellipse(10, 10, 54, 50, "#8a6a4a")
    g.ellipse(14, 12, 50, 42, "#9a7a5a")
    g.arc(10, 6, 54, 34, 0, 180, "#3a2a1a", 5)
    g.ellipse(20, 24, 28, 32, "#1a1a1a")
    g.ellipse(36, 24, 44, 32, "#1a1a1a")
    g.ellipse(22, 25, 25, 28, "#e74c3c")
    g.ellipse(38, 25, 41, 28, "#e74c3c")
    g.ellipse(28, 32, 36, 42, "#6a4a2a")
    # Barbe en couches
    g.arc(16, 36, 48, 64, 180, 180, "#3a2a1a", 5)
    g.arc(20, 40, 44, 62, 180, 180, "#4a3a2a", 3)


def _dragon(g: IconPainter):
    g.fond(FONDS["Dragonnet"])
    # Cornes striées
    g.polygon([(18, 20), (10, 2), (26, 16)], "#f1c40f")
    g.ligne(16, 6, 22, 14, "#b8860b", 1)
    g.polygon([(46, 20), (54, 2), (38, 16)], "#f1c40f")
    g.ligne(48, 6, 42, 14, "#b8860b", 1)
    # Tête avec écailles
    g.ellipse(14, 14, 50, 48, "#c04030")
    g.ellipse(18, 16, 46, 40, "#d05040")
    for ex, ey in ((22, 20), (30, 18), (38, 20), (26, 26), (34, 26)):
        g.arc(ex, ey, ex + 6, ey + 4, 0, 180, "#a03020", 1)
    g.ellipse(22, 36, 42, 56, "#a03020")
    # Yeux fendus luisants
    _yeux(g, 20, 24, 30, 32)
    _yeux(g, 34, 24, 44, 32)
    g.ligne(25, 24, 25, 32, "#1a1a1a", 2)
    g.ligne(39, 24, 39, 32, "#1a1a1a", 2)
    # Flamme double
    g.polygon([(32, 50), (25, 62), (32, 57), (39, 62)], "#f39c12")
    g.polygon([(32, 53), (29, 60), (35, 60)], "#f1c40f")


def _dragon_adulte(g: IconPainter):
    g.fond(FONDS["Dragon"])
    # Ailes membraneuses avec osselets
    g.polygon([(32, 30), (4, 12), (10, 34), (2, 40), (20, 44)], "#5a1008")
    g.polygon([(32, 30), (60, 12), (54, 34), (62, 40), (44, 44)], "#5a1008")
    g.ligne(32, 30, 6, 16, "#8a2a18", 1)
    g.ligne(32, 30, 58, 16, "#8a2a18", 1)
    g.ligne(32, 30, 12, 36, "#8a2a18", 1)
    g.ligne(32, 30, 52, 36, "#8a2a18", 1)
    # Cornes ramifiées
    g.polygon([(20, 20), (12, 2), (28, 16)], "#f1c40f")
    g.ligne(16, 8, 10, 4, "#f1c40f", 2)
    g.polygon([(44, 20), (52, 2), (36, 16)], "#f1c40f")
    g.ligne(48, 8, 54, 4, "#f1c40f", 2)
    # Tête avec écailles
    g.ellipse(16, 14, 48, 46, "#a03020")
    g.ellipse(20, 16, 44, 38, "#b03828")
    for ex, ey in ((24, 20), (32, 18), (40, 20)):
        g.arc(ex, ey, ex + 6, ey + 4, 0, 180, "#7a1a10", 1)
    g.ellipse(22, 34, 42, 54, "#7a1a10")
    _yeux(g, 20, 22, 30, 30, "#f1c40f")
    _yeux(g, 34, 22, 44, 30, "#f1c40f")
    g.ligne(25, 22, 25, 30, "#1a1a1a", 2)
    g.ligne(39, 22, 39, 30, "#1a1a1a", 2)
    # Flamme double
    g.polygon([(32, 48), (25, 62), (32, 56), (39, 62)], "#f39c12")
    g.polygon([(32, 51), (29, 59), (35, 59)], "#f1c40f")


ICONNES = {
    "Guerrier": _guerrier, "Voyou": _voyou, "Prêtre": _pretre, "Mage": _mage,
    "Chaman": _chaman, "Marchand": _marchand, "Artisan": _artisan,
    "Gobelin": _gobelin, "Loup géant": _loup, "Squelette": _squelette,
    "Orc": _orc, "Troll": _troll, "Dragonnet": _dragon, "Dragon": _dragon_adulte,
}


def peindre_iconne(painter: QPainter, nom: str, rect: QRectF):
    """Dessine l'icône de `nom` (classe ou monstre) dans le rectangle donné."""
    dessin = ICONNES.get(nom)
    g = IconPainter(painter, rect)
    if dessin is None:
        g.fond("#444466")
        g.texte(24, 44, (nom[0].upper() if nom else "?"), "#ffffff", 28, bold=True)
        return
    dessin(g)


def icone_pour_personnage(p) -> str:
    """Nom de l'icône : type de monstre si connu, sinon classe du personnage."""
    return p.nom if p.nom in ICONNES else p.classe
