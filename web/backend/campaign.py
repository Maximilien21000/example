#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Système de campagne : carte du monde avec biomes, combats, donjons et quêtes.
"""

from __future__ import annotations

import random
import sys
from pathlib import Path
from typing import Any, Optional

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import rpg_runequest as rpg  # noqa: E402


# ─── Définition des biomes ───

BIOMES = [
    {
        "id": "foret_gobelins",
        "nom": "Forêt des Gobelins",
        "environnement": "foret",
        "description": "Une forêt sombre peuplée de gobelins et de loups géants.",
        "monstres": ["Gobelin", "Loup géant"],
        "boss": "Loup géant",
        "boss_nom": "Le Chef de Meute",
        "nb_combats": 3,
        "quete": {"nom": "Purger la forêt", "cible": 5, "type": "tuer"},
        "recompense": "Cape d'ombres",
    },
    {
        "id": "grotte_squelettes",
        "nom": "Grotte des Squelettes",
        "environnement": "grotte",
        "description": "Des galeries souterraines hantées par des squelettes.",
        "monstres": ["Squelette", "Orc"],
        "boss": "Orc",
        "boss_nom": "Le Chef des Morts",
        "nb_combats": 3,
        "quete": {"nom": "Libérer les âmes", "cible": 5, "type": "tuer"},
        "recompense": "Cotte de mailles",
    },
    {
        "id": "cave_orcs",
        "nom": "Cave des Orcs",
        "environnement": "cave",
        "description": "Une cave fortifiée où règnent les orcs.",
        "monstres": ["Orc", "Troll"],
        "boss": "Troll",
        "boss_nom": "Le Warchief",
        "nb_combats": 3,
        "quete": {"nom": "Vaincre le Warchief", "cible": 1, "type": "boss"},
        "recompense": "Armure de plates",
    },
    {
        "id": "donjon_dragons",
        "nom": "Donjon des Dragons",
        "environnement": "salle",
        "description": "Le repaire légendaire des dragonnets et dragons.",
        "monstres": ["Dragonnet", "Dragon"],
        "boss": "Dragon",
        "boss_nom": "Le Dragon Antique",
        "nb_combats": 3,
        "quete": {"nom": "Tuer le Dragon Antique", "cible": 1, "type": "boss"},
        "recompense": "Armure draconique",
    },
]


class EtatBiome:
    """État de progression d'un biome."""

    def __init__(self, biome_id: str):
        self.biome_id = biome_id
        self.combats_faits = 0
        self.donjon_termine = False
        self.tues = 0  # pour les quêtes
        self.quete_terminee = False

    def est_debloque(self, biomes_precedents: list["EtatBiome"]) -> bool:
        """Un biome est débloqué si le précédent est terminé."""
        if not biomes_precedents:
            return True
        return all(b.donjon_termine for b in biomes_precedents)

    def est_termine(self) -> bool:
        return self.donjon_termine

    def progression(self) -> dict:
        biome = next(b for b in BIOMES if b["id"] == self.biome_id)
        return {
            "id": self.biome_id,
            "nom": biome["nom"],
            "combats_faits": self.combats_faits,
            "nb_combats": biome["nb_combats"],
            "donjon_termine": self.donjon_termine,
            "quete_terminee": self.quete_terminee,
            "tues": self.tues,
            "quete_cible": biome["quete"]["cible"],
        }


class Campaign:
    """Gestione la campagne : biomes, progression, quêtes."""

    def __init__(self):
        self.etats = {b["id"]: EtatBiome(b["id"]) for b in BIOMES}

    def biome_par_id(self, biome_id: str) -> dict:
        return next(b for b in BIOMES if b["id"] == biome_id)

    def biomes_disponibles(self) -> list[dict]:
        """Liste les biomes avec leur état de déverrouillage."""
        result = []
        precedent_termine = True
        for biome in BIOMES:
            etat = self.etats[biome["id"]]
            disponible = precedent_termine
            result.append({
                **biome,
                "disponible": disponible,
                "termine": etat.est_termine(),
                "progression": etat.progression(),
            })
            if not etat.est_termine():
                precedent_termine = False
        return result

    def biome_courant(self) -> Optional[dict]:
        """Le premier biome disponible non terminé."""
        for b in self.biomes_disponibles():
            if b["disponible"] and not b["termine"]:
                return b
        return None

    def combat_victoire(self, biome_id: str, type_monstre: str):
        """Enregistre une victoire de combat dans un biome."""
        etat = self.etats[biome_id]
        etat.combats_faits += 1
        etat.tues += 1
        biome = self.biome_par_id(biome_id)
        # Vérifier la quête
        if not etat.quete_terminee and etat.tues >= biome["quete"]["cible"]:
            etat.quete_terminee = True
            return True  # quête terminée
        return False

    def donjon_victoire(self, biome_id: str):
        """Marque le donjon du biome comme terminé."""
        etat = self.etats[biome_id]
        etat.donjon_termine = True
        etat.quete_terminee = True

    def etat_global(self) -> dict:
        return {
            "biomes": self.biomes_disponibles(),
            "biome_courant": self.biome_courant(),
        }
