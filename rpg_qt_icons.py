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
        self.p.setPen(QPen(QColor("#1a1a2e"), 2))
        self.p.setBrush(QColor(couleur))
        self.p.drawEllipse(self.rect(2, 2, 62, 62))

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


def _guerrier(g: IconPainter):
    g.fond(FONDS["Guerrier"])
    g.ligne(32, 10, 32, 50, "#d0d0d0", 5)
    g.polygon([(32, 6), (28, 14), (36, 14)], "#d0d0d0")
    g.ligne(22, 42, 42, 42, "#f1c40f", 4)
    g.arc(12, 14, 52, 54, 0, 180, "#c0c0c0", 4)


def _pretre(g: IconPainter):
    g.fond("#4a3a1a")
    g.rectangle(28, 10, 36, 54, "#f1c40f")
    g.rectangle(16, 22, 48, 30, "#f1c40f")
    g.arc(20, 2, 44, 14, 0, 180, "#fff3b0", 2)


def _mage(g: IconPainter):
    g.fond(FONDS["Mage"])
    g.polygon([(32, 6), (12, 40), (52, 40)], "#3a2a6e", "#8e6fd0")
    g.rectangle(10, 40, 54, 46, "#8e6fd0")
    g.texte(24, 34, "★", "#f1c40f", 20)


def _voyou(g: IconPainter):
    g.fond(FONDS["Voyou"])
    g.polygon([(32, 8), (14, 46), (50, 46)], "#1e3a24", "#4a7a5a")
    g.ellipse(24, 26, 40, 42, "#0a0a0a")
    g.ligne(46, 30, 56, 50, "#d0d0d0", 3)


def _chaman(g: IconPainter):
    g.fond(FONDS["Chaman"])
    g.ellipse(16, 14, 48, 50, "#d4a860", "#7a5230", 2)
    g.ellipse(22, 24, 30, 32, "#1a1a1a")
    g.ellipse(34, 24, 42, 32, "#1a1a1a")
    for dx in (20, 32, 44):
        g.ligne(dx, 14, dx - 4, 2, "#e94560", 2)


def _marchand(g: IconPainter):
    g.fond("#4a3a10")
    g.rectangle(16, 26, 48, 54, "#8b6914", "#f1c40f", 2)
    g.ligne(20, 26, 26, 14, "#f1c40f", 2)
    g.ligne(44, 26, 38, 14, "#f1c40f", 2)
    g.ellipse(26, 34, 38, 46, "#f1c40f")


def _artisan(g: IconPainter):
    g.fond(FONDS["Artisan"])
    g.rectangle(14, 12, 50, 26, "#9a9a9a", "#d0d0d0")
    g.ligne(32, 26, 32, 56, "#8b5a2a", 5)


def _gobelin(g: IconPainter):
    g.fond(FONDS["Gobelin"])
    g.polygon([(18, 26), (2, 14), (16, 40)], "#6a9a4a")
    g.polygon([(46, 26), (62, 14), (48, 40)], "#6a9a4a")
    g.ellipse(16, 16, 48, 52, "#7aba55")
    g.ellipse(22, 26, 30, 34, "#f1c40f")
    g.ellipse(34, 26, 42, 34, "#f1c40f")
    g.polygon([(26, 44), (29, 52), (32, 44)], "#ffffff")
    g.polygon([(32, 44), (35, 52), (38, 44)], "#ffffff")


def _loup(g: IconPainter):
    g.fond(FONDS["Loup géant"])
    g.polygon([(18, 22), (14, 4), (30, 18)], "#8a8a8a")
    g.polygon([(46, 22), (50, 4), (34, 18)], "#8a8a8a")
    g.ellipse(14, 16, 50, 50, "#9a9a9a")
    g.polygon([(24, 38), (40, 38), (32, 56)], "#b0b0b0")
    g.ellipse(29, 48, 35, 54, "#1a1a1a")
    g.ellipse(20, 26, 28, 32, "#f1c40f")
    g.ellipse(36, 26, 44, 32, "#f1c40f")


def _squelette(g: IconPainter):
    g.fond(FONDS["Squelette"])
    g.ellipse(16, 10, 48, 44, "#e8e8e8")
    g.rectangle(24, 40, 40, 54, "#e8e8e8")
    g.ellipse(21, 22, 31, 34, "#1a1a1a")
    g.ellipse(33, 22, 43, 34, "#1a1a1a")
    g.polygon([(32, 34), (29, 40), (35, 40)], "#1a1a1a")
    for dx in (25, 30, 35):
        g.ligne(dx, 44, dx, 52, "#1a1a1a", 1)


def _orc(g: IconPainter):
    g.fond(FONDS["Orc"])
    g.ellipse(12, 12, 52, 52, "#4a6a32")
    g.ligne(18, 24, 30, 28, "#1a1a1a", 3)
    g.ligne(46, 24, 34, 28, "#1a1a1a", 3)
    g.ellipse(21, 28, 29, 34, "#e74c3c")
    g.ellipse(35, 28, 43, 34, "#e74c3c")
    g.polygon([(22, 42), (26, 58), (30, 42)], "#ffffff")
    g.polygon([(34, 42), (38, 58), (42, 42)], "#ffffff")


def _troll(g: IconPainter):
    g.fond(FONDS["Troll"])
    g.ellipse(10, 10, 54, 50, "#8a6a4a")
    g.arc(10, 6, 54, 34, 0, 180, "#3a2a1a", 5)
    g.ellipse(20, 24, 28, 32, "#1a1a1a")
    g.ellipse(36, 24, 44, 32, "#1a1a1a")
    g.ellipse(29, 32, 35, 40, "#6a4a2a")
    g.arc(18, 36, 46, 62, 180, 180, "#3a2a1a", 4)


def _dragon(g: IconPainter):
    g.fond(FONDS["Dragonnet"])
    g.polygon([(18, 20), (10, 2), (26, 16)], "#f1c40f")
    g.polygon([(46, 20), (54, 2), (38, 16)], "#f1c40f")
    g.ellipse(14, 14, 50, 48, "#c04030")
    g.ellipse(22, 36, 42, 56, "#a03020")
    g.ellipse(20, 24, 30, 32, "#f1c40f")
    g.ellipse(34, 24, 44, 32, "#f1c40f")
    g.ligne(25, 24, 25, 32, "#1a1a1a", 2)
    g.ligne(39, 24, 39, 32, "#1a1a1a", 2)
    g.polygon([(32, 50), (25, 62), (32, 57), (39, 62)], "#f39c12")
    g.polygon([(32, 53), (29, 60), (35, 60)], "#f1c40f")


def _dragon(g: IconPainter):
    """Dragonnet : tête de dragon avec cornes et flamme."""
    g.fond(FONDS["Dragonnet"])
    g.polygon([(18, 20), (10, 2), (26, 16)], "#f1c40f")
    g.polygon([(46, 20), (54, 2), (38, 16)], "#f1c40f")
    g.ellipse(14, 14, 50, 48, "#c04030")
    g.ellipse(22, 36, 42, 56, "#a03020")
    g.ellipse(20, 24, 30, 32, "#f1c40f")
    g.ellipse(34, 24, 44, 32, "#f1c40f")
    g.ligne(25, 24, 25, 32, "#1a1a1a", 2)
    g.ligne(39, 24, 39, 32, "#1a1a1a", 2)
    g.polygon([(32, 50), (25, 62), (32, 57), (39, 62)], "#f39c12")
    g.polygon([(32, 53), (29, 60), (35, 60)], "#f1c40f")


def _dragon_adulte(g: IconPainter):
    """Dragon : tête plus imposante avec ailes stylisées."""
    g.fond(FONDS["Dragon"])
    g.polygon([(32, 30), (4, 12), (10, 34), (2, 40), (20, 44)], "#5a1008")
    g.polygon([(32, 30), (60, 12), (54, 34), (62, 40), (44, 44)], "#5a1008")
    g.polygon([(20, 20), (12, 2), (28, 16)], "#f1c40f")
    g.polygon([(44, 20), (52, 2), (36, 16)], "#f1c40f")
    g.ellipse(16, 14, 48, 46, "#a03020")
    g.ellipse(22, 34, 42, 54, "#7a1a10")
    g.ellipse(20, 22, 30, 30, "#f1c40f")
    g.ellipse(34, 22, 44, 30, "#f1c40f")
    g.ligne(25, 22, 25, 30, "#1a1a1a", 2)
    g.ligne(39, 22, 39, 30, "#1a1a1a", 2)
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
