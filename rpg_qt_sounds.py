#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Effets sonores procéduraux pour le RPG RuneQuest (Qt).

Les sons sont GÉNÉRÉS en WAV avec la bibliothèque standard (wave/math/random)
au premier lancement — aucun fichier audio externe n'est nécessaire.
Lecture via QSoundEffect (PySide6.QtMultimedia).
"""

from __future__ import annotations

import math
import os
import random
import struct
import tempfile
import wave

TAUX = 22050  # Hz

# Nom des effets sonores disponibles
SONS = ["impact", "rate", "sort", "victoire", "defaite", "niveau", "clic"]


def _sine(freq: float, t: float) -> float:
    return math.sin(2 * math.pi * freq * t)


def _enveloppe(t: float, duree: float) -> float:
    """Enveloppe exponentielle décroissante."""
    return math.exp(-4 * t / duree)


def _gen_impact(duree=0.25):
    """Coup d'épée / impact : bruit + ton grave."""
    n = int(TAUX * duree)
    return [(0.6 * random.uniform(-1, 1) + 0.4 * _sine(110, i / TAUX))
            * _enveloppe(i / TAUX, duree) * 0.8 for i in range(n)]


def _gen_rate(duree=0.18):
    """Attaque ratée : sifflement descendant doux."""
    n = int(TAUX * duree)
    out = []
    phase = 0.0
    for i in range(n):
        t = i / TAUX
        freq = 500 - 300 * (t / duree)
        phase += 2 * math.pi * freq / TAUX
        out.append(0.35 * math.sin(phase) * _enveloppe(t, duree))
    return out


def _gen_sort(duree=0.45):
    """Sortilège : ton montant magique."""
    n = int(TAUX * duree)
    out = []
    phase = 0.0
    for i in range(n):
        t = i / TAUX
        freq = 300 + 600 * (t / duree)
        phase += 2 * math.pi * freq / TAUX
        env = min(1.0, t * 8) * _enveloppe(t, duree)
        out.append(0.4 * math.sin(phase) * env)
    return out


def _gen_notes(notes, note_duree=0.14):
    """Séquence de notes (fréquences) avec enveloppe."""
    out = []
    for freq in notes:
        n = int(TAUX * note_duree)
        for i in range(n):
            t = i / TAUX
            env = min(1.0, t * 20) * _enveloppe(t, note_duree)
            out.append(0.45 * _sine(freq, t) * env)
    return out


def _gen_victoire():
    return _gen_notes([523.25, 659.25, 783.99, 1046.5], 0.13)  # do-mi-sol-do


def _gen_defaite():
    return _gen_notes([392.0, 329.63, 261.63], 0.22)  # descendant


def _gen_niveau():
    return _gen_notes([523.25, 587.33, 659.25, 783.99], 0.09)


def _gen_clic(duree=0.06):
    n = int(TAUX * duree)
    return [0.3 * _sine(900, i / TAUX) * _enveloppe(i / TAUX, duree)
            for i in range(n)]


GENERATEURS = {
    "impact": _gen_impact,
    "rate": _gen_rate,
    "sort": _gen_sort,
    "victoire": _gen_victoire,
    "defaite": _gen_defaite,
    "niveau": _gen_niveau,
    "clic": _gen_clic,
}


def generer_son(fichier: str, samples: list):
    """Écrit un fichier WAV 16 bits mono à partir d'échantillons [-1, 1]."""
    with wave.open(fichier, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(TAUX)
        frames = b"".join(
            struct.pack("<h", int(max(-1.0, min(1.0, s)) * 32767))
            for s in samples)
        w.writeframes(frames)


def generer_sons(dossier: str):
    """Génère tous les fichiers WAV s'ils n'existent pas déjà."""
    os.makedirs(dossier, exist_ok=True)
    for nom in SONS:
        fichier = os.path.join(dossier, nom + ".wav")
        if not os.path.exists(fichier):
            generer_son(fichier, GENERATEURS[nom]())


class SoundManager:
    """Gestionnaire d'effets sonores (QSoundEffect)."""

    def __init__(self, dossier: str | None = None):
        self.dossier = dossier or os.path.join(
            tempfile.gettempdir(), "rpg_runequest_sounds")
        self.actif = True
        self.effects = {}
        try:
            from PySide6.QtMultimedia import QSoundEffect
            from PySide6.QtCore import QUrl
        except ImportError:
            self.actif = False
            return
        generer_sons(self.dossier)
        for nom in SONS:
            eff = QSoundEffect()
            eff.setSource(QUrl.fromLocalFile(
                os.path.join(self.dossier, nom + ".wav")))
            eff.setVolume(0.6)
            self.effects[nom] = eff

    def jouer(self, nom: str):
        """Joue un effet sonore par son nom (impact, sort, victoire...)."""
        if not self.actif or nom not in self.effects:
            return
        eff = self.effects[nom]
        eff.stop()
        eff.play()

    def basculer(self) -> bool:
        """Active/désactive les sons. Retourne le nouvel état."""
        self.actif = not self.actif
        return self.actif
