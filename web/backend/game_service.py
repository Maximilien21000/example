#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Service de jeu pour l'API FastAPI.
Encapsule le moteur RuneQuest (rpg_runequest.py) avec un état de session
sérialisable pour le frontend React.
"""

from __future__ import annotations

import json
import os
import random
import sys
from pathlib import Path
from typing import Any, Optional

# Le moteur est à la racine du dépôt (web/backend -> racine)
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import rpg_runequest as rpg  # noqa: E402
from campaign import Campaign  # noqa: E402


def perso_dict(p: rpg.Personnage) -> dict:
    """Sérialise un personnage pour l'API."""
    return {
        "nom": p.nom,
        "classe": p.classe,
        "niveau": p.niveau,
        "pv": p.PV,
        "pv_max": p.PV_max,
        "mp": p.MP,
        "mp_max": p.MP_max,
        "for": p.FOR, "con": p.CON, "siz": p.SIZ, "dex": p.DEX,
        "int": p.INT, "pow": p.POW, "cha": p.CHA,
        "xp": p.xp,
        "xp_suil": p.seuil_niveau(),
        "competences": dict(p.competences),
        "armes": [{"nom": a.nom, "degats": a.degats} for a in p.armes],
        "arme_eq": p.arme_eq.nom if p.arme_eq else None,
        "armure_eq": p.armure_eq.nom if p.armure_eq else None,
        "gant_eq": p.gant_eq.nom if p.gant_eq else None,
        "arme_active": p.arme_active().nom,
        "protection": p.protection_totale(),
        "esquive_bonus": p.bonus_esquive_total(),
        "au_sol": p.PV <= 0,
    }


def eq_dict(eq: rpg.Equipement) -> dict:
    return {
        "nom": eq.nom,
        "type": eq.type,
        "degats": eq.degats,
        "protection": eq.protection,
        "bonus_esquive": eq.bonus_esquive,
        "effet": eq.effet,
        "valeur": eq.valeur,
        "classes": list(eq.classes),
        "force_min": eq.force_min,
        "description": rpg._desc_obj(eq),
    }


class SessionJeu:
    """Une session de jeu : état complet sérialisable pour le frontend."""

    SAUVEGARDE_WEB = os.path.join(
        os.path.expanduser("~"), ".rpg_runequest_web_session.json")

    def __init__(self):
        self.equipe = rpg.Equipe()
        self.combat: Optional[rpg.Combat] = None
        self.donjon: Optional[rpg.Donjon] = None
        self.donjon_combat = False
        self.contexte = "accueil"  # accueil | fiche | combat | donjon | carte
        self.heros_a_jouer: list[rpg.Personnage] = []
        self.messages: list[str] = []
        self.campaign = Campaign()
        self.biome_combat_en_cours: Optional[str] = None  # id du biome

    # ------------------------------------------------------------------
    # Persistance
    # ------------------------------------------------------------------
    def sauvegarder(self):
        """Sauvegarde l'équipe et le contexte dans un fichier JSON."""
        try:
            data = {
                "equipe": self.equipe.to_dict() if self.equipe.membres else None,
                "contexte": self.contexte if self.equipe.membres else "accueil",
            }
            with open(self.SAUVEGARDE_WEB, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except OSError:
            pass

    def charger(self) -> bool:
        """Charge la session sauvegardée. Retourne True si une sauvegarde existait."""
        if not os.path.exists(self.SAUVEGARDE_WEB):
            return False
        try:
            with open(self.SAUVEGARDE_WEB, "r", encoding="utf-8") as f:
                data = json.load(f)
            if data and data.get("equipe"):
                self.equipe = rpg.Equipe.from_dict(data["equipe"])
                # On repart sur la fiche d'équipe (pas de combat/donjon en cours)
                self.contexte = "fiche"
                self.combat = None
                self.donjon = None
                self.donjon_combat = False
                self.heros_a_jouer = []
                self._msg("Session rechargée depuis la sauvegarde.")
                return True
        except (OSError, ValueError, KeyError, TypeError):
            pass
        return False

    # ------------------------------------------------------------------
    def _msg(self, texte: str):
        self.messages.append(texte)

    def _nets_messages(self):
        self.messages = []

    # ------------------------------------------------------------------
    def nouvelle_equipe(self, membres_data: list[dict]):
        self._nets_messages()
        membres = []
        for i, data in enumerate(membres_data[:3]):
            nom = (data.get("nom") or "").strip() or f"Aventurier{i + 1}"
            classe = data.get("classe") or rpg.Classes.GUERRIER
            if classe not in rpg.MODIFICATEURS_CLASSE:
                classe = rpg.Classes.GUERRIER
            membres.append(rpg.creer_personnage(nom, classe))
        self.equipe = rpg.Equipe(membres=membres)
        self.combat = None
        self.donjon = None
        self.donjon_combat = False
        self.contexte = "fiche"
        self._msg("Votre équipe est formée !")
        self.sauvegarder()

    # ------------------------------------------------------------------
    def combat_rapide(self):
        self._nets_messages()
        if not self.equipe.membres:
            self._msg("Créez d'abord une équipe.")
            return
        niveau = self.equipe.niveau_max()
        types = rpg.types_monstres_pour_niveau(niveau)
        self.ennemis = [rpg.creer_monstre(random.choice(types), niveau)
                        for _ in range(2)]
        env = random.choice(rpg.ENVIRONNEMENTS)
        self.combat = rpg.Combat(self.equipe.membres, self.ennemis,
                                 inventaire=self.equipe.inventaire,
                                 environnement=env)
        self.donjon = None
        self.donjon_combat = False
        self.heros_a_jouer = self.combat.heroes_vivants()
        self.contexte = "combat"
        self._msg(f"Des monstres surgissent dans la {env}!")
        self.sauvegarder()

    # ------------------------------------------------------------------
    def lancer_donjon(self):
        self._nets_messages()
        if not self.equipe.membres:
            self._msg("Créez d'abord une équipe.")
            return
        self.donjon = rpg.Donjon(self.equipe.niveau_max())
        self.donjon_combat = False
        self.contexte = "donjon"
        self._msg(f"Vous entrez dans un donjon de {len(self.donjon.salles)} salles!")
        self.sauvegarder()

    # ------------------------------------------------------------------
    def _salle_courante(self) -> Optional[rpg.Salle]:
        if self.donjon is None or self.donjon.termine():
            return None
        return self.donjon.salle_courante()

    def donjon_affronter(self):
        """Commence le combat de la salle courante."""
        self._nets_messages()
        salle = self._salle_courante()
        if salle is None:
            return
        if salle.type not in (rpg.TYPE_COMBAT, rpg.TYPE_BOSS):
            self._msg("Cette salle ne contient pas de combat.")
            return
        self.ennemis = salle.monstres
        self.combat = rpg.Combat(self.equipe.membres, self.ennemis,
                                 inventaire=self.equipe.inventaire,
                                 environnement=salle.environnement)
        self.donjon_combat = True
        self.heros_a_jouer = self.combat.heroes_vivants()
        self.contexte = "combat"
        self._msg(f"Combat dans la salle {self.donjon.index + 1} ({salle.environnement})!")
        self.sauvegarder()

    def donjon_salle_simple(self):
        """Résout une salle trésor ou piège."""
        self._nets_messages()
        salle = self._salle_courante()
        if salle is None:
            return
        if salle.type == rpg.TYPE_TREASURE:
            self._msg(rpg.ouvrir_coffre(self.equipe, salle))
        elif salle.type == rpg.TYPE_PIEGE:
            meneur = self.equipe.premier_vivant()
            if meneur:
                self._msg(rpg.defuser_piege(meneur))
        else:
            self._msg("Aucune action à faire ici.")
            return
        if self.equipe.est_terminee():
            self._msg("Votre équipe est à terre... FIN.")
            self.contexte = "fiche"
            self.donjon = None
            return
        for m in self.equipe.membres:
            while m.ameliorations_en_attente > 0:
                # Choix auto pour l'API : première compétence
                m.choisir_amelioration(sorted(m.competences.keys())[0])
        self.donjon.avancer()
        if self.donjon.termine():
            self._msg("🎉 DONJON TERMINÉ!")
            self.contexte = "fiche"
            self.donjon = None
        self.sauvegarder()

    # ------------------------------------------------------------------
    def jouer_action(self, action_index: int, cible_index: Optional[int] = None):
        """Joue l'action d'indice `action_index` du héros actif."""
        self._nets_messages()
        if self.combat is None or self.combat.est_fini() or not self.heros_a_jouer:
            self._msg("Pas de combat en cours.")
            return
        hero = self.heros_a_jouer[0]
        actions = self.combat.actions_disponibles(hero)
        if not (0 <= action_index < len(actions)):
            self._msg("Action invalide.")
            return
        action = actions[action_index]

        cible = None
        if action.get("cible_type"):
            if action["cible_type"] == "ennemi":
                vivants = self.combat.ennemis_vivants()
            else:
                vivants = self.combat.heroes_vivants()
            if vivants:
                idx = cible_index if (cible_index is not None
                                      and 0 <= cible_index < len(vivants)) else 0
                cible = vivants[idx]

        niveaux_avant = {id(h): h.niveau for h in self.equipe.membres}
        msgs = self.combat.jouer_action_hero(hero, action, cible)
        for m in msgs:
            self._msg(m)
        self.heros_a_jouer.pop(0)

        if not self.heros_a_jouer and not self.combat.est_fini():
            for m in self.combat.tour_ennemis():
                self._msg(m)
            self.combat.fin_manche()
            self.heros_a_jouer = self.combat.heroes_vivants()

        for h in self.equipe.membres:
            if h.niveau > niveaux_avant.get(id(h), h.niveau):
                self._msg(f"★ {h.nom} PASSE AU NIVEAU {h.niveau}! ★")
                while h.ameliorations_en_attente > 0:
                    h.choisir_amelioration(sorted(h.competences.keys())[0])

        if self.combat.est_fini():
            self._msg("=== " + self.combat.resultat() + " ===")
            heroes_survivent = bool(self.combat.heroes_vivants())
            if heroes_survivent:
                self._maj_campagne_apres_combat()
            if not heroes_survivent:
                self._msg("Votre équipe est à terre... FIN.")
                self.contexte = "fiche"
                self.combat = None
                self.donjon = None
            elif self.donjon_combat:
                self.donjon.avancer()
                self.donjon_combat = False
                self.combat = None
                if self.donjon.termine():
                    self._msg("🎉 DONJON TERMINÉ!")
                    self.contexte = "fiche"
                    self.donjon = None
                else:
                    self.contexte = "donjon"
            else:
                self.contexte = "fiche"
                self.combat = None
        self.sauvegarder()

    # ------------------------------------------------------------------
    def equiper(self, membre_index: int, objet_nom: str):
        self._nets_messages()
        if not (0 <= membre_index < len(self.equipe.membres)):
            self._msg("Membre invalide.")
            return
        membre = self.equipe.membres[membre_index]
        self._msg(self.equipe.equiper(membre, objet_nom))
        self.sauvegarder()

    def utiliser(self, membre_index: int, objet_nom: str):
        self._nets_messages()
        if not (0 <= membre_index < len(self.equipe.membres)):
            self._msg("Membre invalide.")
            return
        membre = self.equipe.membres[membre_index]
        self._msg(self.equipe.utiliser_conso(membre, objet_nom))
        self.sauvegarder()

    def rejouer(self):
        self._nets_messages()
        self.equipe = rpg.Equipe()
        self.combat = None
        self.donjon = None
        self.donjon_combat = False
        self.heros_a_jouer = []
        self.contexte = "accueil"
        self.sauvegarder()

    # ------------------------------------------------------------------
    def fuir(self):
        """Tente de fuir le combat en cours (jet de DEX)."""
        self._nets_messages()
        if self.combat is None or self.combat.est_fini():
            self._msg("Pas de combat en cours.")
            return
        # Le héros le plus rapide tente la fuite
        vivants = [h for h in self.equipe.membres if h.PV > 0]
        if not vivants:
            return
        plus_rapide = max(vivants, key=lambda h: h.DEX)
        reussi, d100 = plus_rapide.jet(plus_rapide.DEX)
        if reussi:
            self._msg(f"💨 {plus_rapide.nom} réussit à fuir (D100={d100}, DEX={plus_rapide.DEX})!")
            self._msg("Vous vous retirez du combat.")
            if self.donjon_combat:
                # En donjon, fuir = abandonner le donjon
                self._msg("Vous abandonnez le donjon...")
                self.donjon = None
                self.donjon_combat = False
            self.combat = None
            self.heros_a_jouer = []
            self.contexte = "fiche"
        else:
            self._msg(f"❌ {plus_rapide.nom} ne parvient pas à fuir (D100={d100}, DEX={plus_rapide.DEX})!")
            self._msg("Les ennemis profitent de votre échec pour attaquer !")
            for m in self.combat.tour_ennemis():
                self._msg(m)
            self.combat.fin_manche()
            self.heros_a_jouer = self.combat.heroes_vivants()
            if self.combat.est_fini():
                self._msg("=== " + self.combat.resultat() + " ===")
                if not self.combat.heroes_vivants():
                    self.contexte = "fiche"
                    self.combat = None
                    self.donjon = None
        self.sauvegarder()

    # ------------------------------------------------------------------
    # Campagne : biomes
    # ------------------------------------------------------------------
    def combat_biome(self, biome_id: str):
        """Lance un combat simple dans un biome."""
        self._nets_messages()
        if not self.equipe.membres:
            self._msg("Créez d'abord une équipe.")
            return
        biome = self.campaign.biome_par_id(biome_id)
        etat = self.campaign.etats[biome_id]
        if etat.combats_faits >= biome["nb_combats"]:
            self._msg(f"Tous les combats de ce biome sont terminés. Entrez dans le donjon !")
            return
        niveau = self.equipe.niveau_max()
        types = biome["monstres"]
        self.ennemis = [rpg.creer_monstre(random.choice(types), niveau)
                        for _ in range(2)]
        self.combat = rpg.Combat(self.equipe.membres, self.ennemis,
                                 inventaire=self.equipe.inventaire,
                                 environnement=biome["environnement"])
        self.donjon = None
        self.donjon_combat = False
        self.biome_combat_en_cours = biome_id
        self.heros_a_jouer = self.combat.heroes_vivants()
        self.contexte = "combat"
        self._msg(f"⚔️ Combat dans {biome['nom']} !")

    def donjon_biome(self, biome_id: str):
        """Lance le donjon final (boss) d'un biome."""
        self._nets_messages()
        if not self.equipe.membres:
            self._msg("Créez d'abord une équipe.")
            return
        biome = self.campaign.biome_par_id(biome_id)
        etat = self.campaign.etats[biome_id]
        if etat.combats_faits < biome["nb_combats"]:
            self._msg(f"Terminez d'abord les {biome['nb_combats']} combats simples !")
            return
        if etat.donjon_termine:
            self._msg(f"Le donjon de ce biome est déjà terminé.")
            return
        niveau = self.equipe.niveau_max()
        # Créer le boss + 2 gardes
        boss = rpg.creer_monstre(biome["boss"], niveau + 1)
        boss.nom = biome["boss_nom"]
        boss.PV_max += 10
        boss.PV = boss.PV_max
        gardes = [rpg.creer_monstre(random.choice(biome["monstres"]), niveau)
                  for _ in range(2)]
        self.ennemis = [boss] + gardes
        self.combat = rpg.Combat(self.equipe.membres, self.ennemis,
                                 inventaire=self.equipe.inventaire,
                                 environnement=biome["environnement"])
        self.donjon = None
        self.donjon_combat = False
        self.biome_combat_en_cours = biome_id + "_boss"
        self.heros_a_jouer = self.combat.heroes_vivants()
        self.contexte = "combat"
        self._msg(f"👑 DONJON : {biome['boss_nom']} vous attend dans {biome['nom']} !")

    def _maj_campagne_apres_combat(self):
        """Met à jour la campagne après la fin d'un combat de biome (victoire)."""
        if not self.biome_combat_en_cours:
            return
        biome_id = self.biome_combat_en_cours
        if biome_id.endswith("_boss"):
            biome_id = biome_id[:-5]
            self.campaign.donjon_victoire(biome_id)
            biome = self.campaign.biome_par_id(biome_id)
            self._msg(f"🏆 {biome['boss_nom']} est vaincu ! Biome terminé !")
            self._msg(f"🎁 Récompense : {biome['recompense']} !")
        else:
            quete_finie = self.campaign.combat_victoire(biome_id, "")
            if quete_finie:
                biome = self.campaign.biome_par_id(biome_id)
                self._msg(f"✅ Quête terminée : {biome['quete']['nom']} !")
        self.biome_combat_en_cours = None

    # ------------------------------------------------------------------
    def etat(self) -> dict:
        """État complet sérialisé pour le frontend."""
        combat_dict = None
        if self.combat is not None:
            hero_actif = self.heros_a_jouer[0] if self.heros_a_jouer else None
            actions = []
            if hero_actif is not None:
                actions = [
                    {"index": i, "label": a["label"],
                     "cible_type": a.get("cible_type"), "disponible": a["disponible"]}
                    for i, a in enumerate(self.combat.actions_disponibles(hero_actif))
                ]
            combat_dict = {
                "tour": self.combat.tour,
                "environnement": self.combat.environnement,
                "hero_actif": hero_actif.nom if hero_actif else None,
                "hero_actif_classe": hero_actif.classe if hero_actif else None,
                "actions": actions,
                "heroes": [perso_dict(h) for h in self.equipe.membres],
                "ennemis": [perso_dict(e) for e in self.combat.ennemis],
                "fini": self.combat.est_fini(),
            }
        donjon_dict = None
        if self.donjon is not None:
            salle = self._salle_courante()
            donjon_dict = {
                "salle_index": self.donjon.index,
                "nb_salles": len(self.donjon.salles),
                "termine": self.donjon.termine(),
                "salle": None if salle is None else {
                    "type": salle.type,
                    "description": salle.description,
                    "environnement": salle.environnement,
                    "monstres": [perso_dict(m) for m in salle.monstres],
                    "est_combat": salle.type in (rpg.TYPE_COMBAT, rpg.TYPE_BOSS),
                    "est_treasure": salle.type == rpg.TYPE_TREASURE,
                    "est_piege": salle.type == rpg.TYPE_PIEGE,
                },
            }
        return {
            "contexte": self.contexte,
            "equipe": {
                "membres": [perso_dict(m) for m in self.equipe.membres],
                "inventaire": [eq_dict(e) for e in self.equipe.inventaire],
            },
            "combat": combat_dict,
            "donjon": donjon_dict,
            "campagne": self.campaign.etat_global(),
            "messages": list(self.messages),
        }
