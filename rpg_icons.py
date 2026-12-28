#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Icônes dessinées sur tk.Canvas pour les classes de personnages et les monstres.
Aucune dépendance externe : tout est dessiné avec des primitives Canvas.

Usage :
    from rpg_icons import peindre_iconne
    canvas = tk.Canvas(parent, width=64, height=64, highlightthickness=0)
    peindre_iconne(canvas, "Guerrier", 0, 0, 64)
"""

from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import tkinter as tk


# Palette par type
FONDS = {
    "Guerrier": "#8e2f2f", "Voyou": "#2f5d3a", "Prêtre": "#d4af37",
    "Mage": "#5b3a8e", "Chaman": "#7a5230", "Marchand": "#b8860b",
    "Artisan": "#5a5a5a",
    "Gobelin": "#4a7a3a", "Loup géant": "#6b6b6b", "Squelette": "#3a3a3a",
    "Orc": "#3d5a2a", "Troll": "#6b4a2a", "Dragonnet": "#a03020",
    "Dragon": "#7a1a10",
}


def _fond(c, x, y, s, couleur):
    """Fond avec contour sombre et reflet lumineux pour du volume."""
    # Contour externe sombre
    c.create_oval(x + 1, y + 1, x + s - 1, y + s - 1, fill="#0d0d18", outline="")
    # Disque couleur
    c.create_oval(x + 3, y + 3, x + s - 3, y + s - 3, fill=couleur, outline="")
    # Reflet lumineux en haut à gauche
    c.create_oval(x + 9, y + 7, x + 25, y + 17, fill="#ffffff", outline="")


def _guerrier(c, x, y, s):
    _fond(c, x, y, s, FONDS["Guerrier"])
    u = s / 64
    # Épée
    c.create_line(x + 32*u, y + 10*u, x + 32*u, y + 50*u,
                  fill="#d0d0d0", width=max(2, int(5*u)))
    c.create_polygon(x + 32*u, y + 6*u, x + 28*u, y + 14*u, x + 36*u, y + 14*u,
                     fill="#d0d0d0")
    c.create_line(x + 22*u, y + 42*u, x + 42*u, y + 42*u,
                  fill="#f1c40f", width=max(2, int(4*u)))
    # Casque
    c.create_arc(x + 12*u, y + 14*u, x + 52*u, y + 54*u,
                 start=0, extent=180, style="arc", outline="#c0c0c0",
                 width=max(2, int(4*u)))


def _pretre(c, x, y, s):
    _fond(c, x, y, s, "#4a3a1a")
    u = s / 64
    # Croix dorée
    c.create_rectangle(x + 28*u, y + 10*u, x + 36*u, y + 54*u, fill="#f1c40f")
    c.create_rectangle(x + 16*u, y + 22*u, x + 48*u, y + 30*u, fill="#f1c40f")
    # Halo
    c.create_oval(x + 20*u, y + 4*u, x + 44*u, y + 12*u,
                  outline="#fff3b0", width=max(1, int(2*u)))


def _mage(c, x, y, s):
    _fond(c, x, y, s, FONDS["Mage"])
    u = s / 64
    # Chapeau pointu
    c.create_polygon(x + 32*u, y + 6*u, x + 12*u, y + 40*u, x + 52*u, y + 40*u,
                     fill="#3a2a6e", outline="#8e6fd0")
    c.create_rectangle(x + 10*u, y + 40*u, x + 54*u, y + 46*u, fill="#8e6fd0")
    # Étoile
    c.create_text(x + 32*u, y + 26*u, text="★", fill="#f1c40f",
                  font=("TkDefaultFont", max(8, int(16*u))))


def _voyou(c, x, y, s):
    _fond(c, x, y, s, FONDS["Voyou"])
    u = s / 64
    # Capuche
    c.create_polygon(x + 32*u, y + 8*u, x + 14*u, y + 46*u, x + 50*u, y + 46*u,
                     fill="#1e3a24", outline="#4a7a5a")
    c.create_oval(x + 24*u, y + 26*u, x + 40*u, y + 42*u, fill="#0a0a0a")
    # Dague
    c.create_line(x + 46*u, y + 30*u, x + 56*u, y + 50*u,
                  fill="#d0d0d0", width=max(2, int(3*u)))


def _chaman(c, x, y, s):
    _fond(c, x, y, s, FONDS["Chaman"])
    u = s / 64
    # Masque
    c.create_oval(x + 16*u, y + 14*u, x + 48*u, y + 50*u, fill="#d4a860",
                  outline="#7a5230", width=max(1, int(2*u)))
    c.create_oval(x + 22*u, y + 24*u, x + 30*u, y + 32*u, fill="#1a1a1a")
    c.create_oval(x + 34*u, y + 24*u, x + 42*u, y + 32*u, fill="#1a1a1a")
    # Plumes
    for dx in (20, 32, 44):
        c.create_line(x + dx*u, y + 14*u, x + (dx - 4)*u, y + 2*u,
                      fill="#e94560", width=max(1, int(2*u)))


def _marchand(c, x, y, s):
    _fond(c, x, y, s, "#4a3a10")
    u = s / 64
    # Sac
    c.create_rectangle(x + 16*u, y + 26*u, x + 48*u, y + 54*u,
                       fill="#8b6914", outline="#f1c40f", width=max(1, int(2*u)))
    c.create_line(x + 20*u, y + 26*u, x + 26*u, y + 14*u, fill="#f1c40f",
                  width=max(1, int(2*u)))
    c.create_line(x + 44*u, y + 26*u, x + 38*u, y + 14*u, fill="#f1c40f",
                  width=max(1, int(2*u)))
    # Pièce
    c.create_oval(x + 26*u, y + 34*u, x + 38*u, y + 46*u, fill="#f1c40f")


def _artisan(c, x, y, s):
    _fond(c, x, y, s, FONDS["Artisan"])
    u = s / 64
    # Marteau
    c.create_rectangle(x + 14*u, y + 12*u, x + 50*u, y + 26*u, fill="#9a9a9a",
                       outline="#d0d0d0")
    c.create_line(x + 32*u, y + 26*u, x + 32*u, y + 56*u,
                  fill="#8b5a2a", width=max(2, int(5*u)))


def _gobelin(c, x, y, s):
    _fond(c, x, y, s, FONDS["Gobelin"])
    u = s / 64
    # Oreilles pointues
    c.create_polygon(x + 18*u, y + 26*u, x + 2*u, y + 14*u, x + 16*u, y + 40*u,
                     fill="#6a9a4a")
    c.create_polygon(x + 46*u, y + 26*u, x + 62*u, y + 14*u, x + 48*u, y + 40*u,
                     fill="#6a9a4a")
    # Tête
    c.create_oval(x + 16*u, y + 16*u, x + 48*u, y + 52*u, fill="#7aba55")
    # Yeux
    c.create_oval(x + 22*u, y + 26*u, x + 30*u, y + 34*u, fill="#f1c40f")
    c.create_oval(x + 34*u, y + 26*u, x + 42*u, y + 34*u, fill="#f1c40f")
    # Dents
    c.create_polygon(x + 26*u, y + 44*u, x + 29*u, y + 52*u, x + 32*u, y + 44*u,
                     fill="#ffffff")
    c.create_polygon(x + 32*u, y + 44*u, x + 35*u, y + 52*u, x + 38*u, y + 44*u,
                     fill="#ffffff")


def _loup(c, x, y, s):
    _fond(c, x, y, s, FONDS["Loup géant"])
    u = s / 64
    # Oreilles
    c.create_polygon(x + 18*u, y + 22*u, x + 14*u, y + 4*u, x + 30*u, y + 18*u,
                     fill="#8a8a8a")
    c.create_polygon(x + 46*u, y + 22*u, x + 50*u, y + 4*u, x + 34*u, y + 18*u,
                     fill="#8a8a8a")
    # Tête
    c.create_oval(x + 14*u, y + 16*u, x + 50*u, y + 50*u, fill="#9a9a9a")
    # Museau
    c.create_polygon(x + 24*u, y + 38*u, x + 40*u, y + 38*u, x + 32*u, y + 56*u,
                     fill="#b0b0b0")
    c.create_oval(x + 29*u, y + 48*u, x + 35*u, y + 54*u, fill="#1a1a1a")
    # Yeux
    c.create_oval(x + 20*u, y + 26*u, x + 28*u, y + 32*u, fill="#f1c40f")
    c.create_oval(x + 36*u, y + 26*u, x + 44*u, y + 32*u, fill="#f1c40f")


def _squelette(c, x, y, s):
    _fond(c, x, y, s, FONDS["Squelette"])
    u = s / 64
    # Crâne
    c.create_oval(x + 16*u, y + 10*u, x + 48*u, y + 44*u, fill="#e8e8e8")
    c.create_rectangle(x + 24*u, y + 40*u, x + 40*u, y + 54*u, fill="#e8e8e8")
    # Orbites
    c.create_oval(x + 21*u, y + 22*u, x + 31*u, y + 34*u, fill="#1a1a1a")
    c.create_oval(x + 33*u, y + 22*u, x + 43*u, y + 34*u, fill="#1a1a1a")
    # Nez et dents
    c.create_polygon(x + 32*u, y + 34*u, x + 29*u, y + 40*u, x + 35*u, y + 40*u,
                     fill="#1a1a1a")
    for dx in (25, 30, 35):
        c.create_line(x + dx*u, y + 44*u, x + dx*u, y + 52*u,
                      fill="#1a1a1a", width=max(1, int(1.5*u)))


def _orc(c, x, y, s):
    _fond(c, x, y, s, FONDS["Orc"])
    u = s / 64
    # Tête massive
    c.create_oval(x + 12*u, y + 12*u, x + 52*u, y + 52*u, fill="#4a6a32")
    # Sourcils
    c.create_line(x + 18*u, y + 24*u, x + 30*u, y + 28*u, fill="#1a1a1a",
                  width=max(2, int(3*u)))
    c.create_line(x + 46*u, y + 24*u, x + 34*u, y + 28*u, fill="#1a1a1a",
                  width=max(2, int(3*u)))
    # Yeux rouges
    c.create_oval(x + 21*u, y + 28*u, x + 29*u, y + 34*u, fill="#e74c3c")
    c.create_oval(x + 35*u, y + 28*u, x + 43*u, y + 34*u, fill="#e74c3c")
    # Crocs
    c.create_polygon(x + 22*u, y + 42*u, x + 26*u, y + 58*u, x + 30*u, y + 42*u,
                     fill="#ffffff")
    c.create_polygon(x + 34*u, y + 42*u, x + 38*u, y + 58*u, x + 42*u, y + 42*u,
                     fill="#ffffff")


def _troll(c, x, y, s):
    _fond(c, x, y, s, FONDS["Troll"])
    u = s / 64
    # Grosse tête
    c.create_oval(x + 10*u, y + 10*u, x + 54*u, y + 50*u, fill="#8a6a4a")
    # Cheveux
    c.create_arc(x + 10*u, y + 6*u, x + 54*u, y + 34*u, start=0, extent=180,
                 style="arc", fill="#3a2a1a", width=max(2, int(5*u)))
    # Yeux
    c.create_oval(x + 20*u, y + 24*u, x + 28*u, y + 32*u, fill="#1a1a1a")
    c.create_oval(x + 36*u, y + 24*u, x + 44*u, y + 32*u, fill="#1a1a1a")
    # Nez et barbe
    c.create_oval(x + 29*u, y + 32*u, x + 35*u, y + 40*u, fill="#6a4a2a")
    c.create_arc(x + 18*u, y + 36*u, x + 46*u, y + 62*u, start=180, extent=180,
                 style="arc", fill="#3a2a1a", width=max(2, int(4*u)))


def _dragon(c, x, y, s):
    _fond(c, x, y, s, FONDS["Dragonnet"])
    u = s / 64
    # Cornes
    c.create_polygon(x + 18*u, y + 20*u, x + 10*u, y + 2*u, x + 26*u, y + 16*u,
                     fill="#f1c40f")
    c.create_polygon(x + 46*u, y + 20*u, x + 54*u, y + 2*u, x + 38*u, y + 16*u,
                     fill="#f1c40f")
    # Tête
    c.create_oval(x + 14*u, y + 14*u, x + 50*u, y + 48*u, fill="#c04030")
    # Museau
    c.create_oval(x + 22*u, y + 36*u, x + 42*u, y + 56*u, fill="#a03020")
    # Yeux
    c.create_oval(x + 20*u, y + 24*u, x + 30*u, y + 32*u, fill="#f1c40f")
    c.create_oval(x + 34*u, y + 24*u, x + 44*u, y + 32*u, fill="#f1c40f")
    c.create_line(x + 25*u, y + 24*u, x + 25*u, y + 32*u, fill="#1a1a1a",
                  width=max(1, int(2*u)))
    c.create_line(x + 39*u, y + 24*u, x + 39*u, y + 32*u, fill="#1a1a1a",
                  width=max(1, int(2*u)))
    # Flamme
    c.create_polygon(x + 32*u, y + 50*u, x + 25*u, y + 62*u, x + 32*u, y + 57*u,
                     x + 39*u, y + 62*u, fill="#f39c12")
    c.create_polygon(x + 32*u, y + 53*u, x + 29*u, y + 60*u, x + 35*u, y + 60*u,
                     fill="#f1c40f")


def _dragon_adulte(c, x, y, s):
    u = s / 64
    _fond(c, x, y, s, FONDS["Dragon"])
    # Ailes stylisées
    c.create_polygon(x + 32*u, y + 30*u, x + 4*u, y + 12*u, x + 10*u, y + 34*u,
                     x + 2*u, y + 40*u, x + 20*u, y + 44*u, fill="#5a1008")
    c.create_polygon(x + 32*u, y + 30*u, x + 60*u, y + 12*u, x + 54*u, y + 34*u,
                     x + 62*u, y + 40*u, x + 44*u, y + 44*u, fill="#5a1008")
    # Cornes
    c.create_polygon(x + 20*u, y + 20*u, x + 12*u, y + 2*u, x + 28*u, y + 16*u,
                     fill="#f1c40f")
    c.create_polygon(x + 44*u, y + 20*u, x + 52*u, y + 2*u, x + 36*u, y + 16*u,
                     fill="#f1c40f")
    # Tête et museau
    c.create_oval(x + 16*u, y + 14*u, x + 48*u, y + 46*u, fill="#a03020")
    c.create_oval(x + 22*u, y + 34*u, x + 42*u, y + 54*u, fill="#7a1a10")
    # Yeux
    c.create_oval(x + 20*u, y + 22*u, x + 30*u, y + 30*u, fill="#f1c40f")
    c.create_oval(x + 34*u, y + 22*u, x + 44*u, y + 30*u, fill="#f1c40f")
    c.create_line(x + 25*u, y + 22*u, x + 25*u, y + 30*u, fill="#1a1a1a",
                  width=max(1, int(2*u)))
    c.create_line(x + 39*u, y + 22*u, x + 39*u, y + 30*u, fill="#1a1a1a",
                  width=max(1, int(2*u)))
    # Flamme
    c.create_polygon(x + 32*u, y + 48*u, x + 25*u, y + 62*u, x + 32*u, y + 56*u,
                     x + 39*u, y + 62*u, fill="#f39c12")
    c.create_polygon(x + 32*u, y + 51*u, x + 29*u, y + 59*u, x + 35*u, y + 59*u,
                     fill="#f1c40f")


ICONNES = {
    "Guerrier": _guerrier, "Voyou": _voyou, "Prêtre": _pretre, "Mage": _mage,
    "Chaman": _chaman, "Marchand": _marchand, "Artisan": _artisan,
    "Gobelin": _gobelin, "Loup géant": _loup, "Squelette": _squelette,
    "Orc": _orc, "Troll": _troll, "Dragonnet": _dragon, "Dragon": _dragon_adulte,
}


def peindre_iconne(canvas: tk.Canvas, nom: str, x: int, y: int, taille: int):
    """Dessine l'icône de `nom` (classe ou monstre) dans la zone (x, y, taille)."""
    dessin = ICONNES.get(nom)
    if dessin is None:
        # Icône générique : médaillon avec initiale
        _fond(canvas, x, y, taille, "#444466")
        canvas.create_text(x + taille / 2, y + taille / 2,
                           text=nom[0].upper() if nom else "?",
                           fill="#ffffff",
                           font=("TkDefaultFont", max(8, taille // 2), "bold"))
        return
    dessin(canvas, x, y, taille)


def icone_pour_personnage(p) -> str:
    """Nom de l'icône pour un personnage : le type de monstre si connu,
    sinon sa classe."""
    return p.nom if p.nom in ICONNES else p.classe
