#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API FastAPI pour le RPG RuneQuest.
Lance le backend avec :  uvicorn main:app --reload
Sert aussi le build React (frontend/dist) en production.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

sys.path.insert(0, str(Path(__file__).resolve().parent))
from game_service import SessionJeu  # noqa: E402

app = FastAPI(title="RPG RuneQuest API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Session unique (jeu solo) — recharge la sauvegarde si elle existe
session = SessionJeu()
session.charger()


# ----------------------------------------------------------------------
# Modèles Pydantic
# ----------------------------------------------------------------------
class MembreInput(BaseModel):
    nom: str
    classe: str


class NouvelleEquipeInput(BaseModel):
    membres: List[MembreInput]


class ActionInput(BaseModel):
    action_index: int
    cible_index: Optional[int] = None


class EquipInput(BaseModel):
    membre_index: int
    objet_nom: str


class UtiliserInput(BaseModel):
    membre_index: int
    objet_nom: str


# ----------------------------------------------------------------------
# Routes
# ----------------------------------------------------------------------
@app.get("/api/etat")
def get_etat():
    return session.etat()


@app.post("/api/nouvelle-equipe")
def nouvelle_equipe(data: NouvelleEquipeInput):
    session.nouvelle_equipe([m.dict() for m in data.membres])
    return session.etat()


@app.post("/api/combat-rapide")
def combat_rapide():
    session.combat_rapide()
    return session.etat()


@app.post("/api/action")
def action(data: ActionInput):
    session.jouer_action(data.action_index, data.cible_index)
    return session.etat()


@app.post("/api/donjon")
def lancer_donjon():
    session.lancer_donjon()
    return session.etat()


@app.post("/api/donjon/affronter")
def donjon_affronter():
    session.donjon_affronter()
    return session.etat()


@app.post("/api/donjon/salle")
def donjon_salle_simple():
    session.donjon_salle_simple()
    return session.etat()


@app.post("/api/inventaire/equiper")
def equiper(data: EquipInput):
    session.equiper(data.membre_index, data.objet_nom)
    return session.etat()


@app.post("/api/inventaire/utiliser")
def utiliser(data: UtiliserInput):
    session.utiliser(data.membre_index, data.objet_nom)
    return session.etat()


@app.post("/api/rejouer")
def rejouer():
    session.rejouer()
    return session.etat()


@app.post("/api/fuir")
def fuir():
    session.fuir()
    return session.etat()


# ----------------------------------------------------------------------
# Campagne : biomes
# ----------------------------------------------------------------------
class BiomeInput(BaseModel):
    biome_id: str


@app.post("/api/biome/combat")
def biome_combat(data: BiomeInput):
    session.combat_biome(data.biome_id)
    return session.etat()


@app.post("/api/biome/donjon")
def biome_donjon(data: BiomeInput):
    session.donjon_biome(data.biome_id)
    return session.etat()


# ----------------------------------------------------------------------
# Service du frontend React (build de production)
# ----------------------------------------------------------------------
DIST = Path(__file__).resolve().parent.parent / "frontend" / "dist"

if DIST.exists():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")

    @app.get("/{full_path:path}")
    def serve_frontend(full_path: str):
        file = DIST / full_path
        if file.is_file():
            return FileResponse(file)
        return FileResponse(DIST / "index.html")
