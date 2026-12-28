#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RPG RuneQuest — Interface graphique (tkinter)
Équipe de 3 personnages. Lancez avec: python3 rpg_gui.py
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import random

from rpg_runequest import (
    Classes, MODIFICATEURS_CLASSE, BESTIAIRE, Personnage, Equipe,
    Combat, Donjon, creer_personnage, creer_monstre, types_monstres_pour_niveau,
    ouvrir_coffre, defuser_piege,
    TYPE_COMBAT, TYPE_TREASURE, TYPE_PIEGE, TYPE_BOSS,
)
from rpg_icons import peindre_iconne, icone_pour_personnage
from rpg_runequest import _desc_obj as desc_obj_eq


COULEURS = {
    "fond": "#1a1a2e",
    "panneau": "#16213e",
    "texte": "#eaeaea",
    "accent": "#e94560",
    "vert": "#2ecc71",
    "rouge": "#e74c3c",
    "or": "#f1c40f",
}


class RPGApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("RPG RuneQuest — Équipe de 3")
        self.geometry("960x700")
        self.configure(bg=COULEURS["fond"])

        self.equipe = Equipe()
        self.ennemis: list[Personnage] = []
        self.combat: Combat | None = None
        self.donjon: Donjon | None = None
        self.donjon_combat = False
        self.heros_a_jouer: list[Personnage] = []  # file des héros de la manche
        self._actions_courantes = []
        self._cibles_courantes = []

        self._style()
        self._accueil()

    def _style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background=COULEURS["panneau"])
        style.configure("TLabel", background=COULEURS["panneau"],
                        foreground=COULEURS["texte"], font=("Segoe UI", 10))
        style.configure("Titre.TLabel", font=("Segoe UI", 20, "bold"),
                        foreground=COULEURS["accent"])
        style.configure("Header.TLabel", font=("Segoe UI", 12, "bold"),
                        foreground=COULEURS["or"])
        style.configure("TButton", font=("Segoe UI", 10), padding=6)
        style.configure("Danger.TButton", foreground=COULEURS["rouge"])
        style.configure("TEntry", font=("Segoe UI", 10))
        style.configure("TCombobox", font=("Segoe UI", 10))
        style.configure("TProgressbar", troughcolor=COULEURS["fond"],
                        background=COULEURS["vert"])

    # ------------------------------------------------------------------
    # CRÉATION DE L'ÉQUIPE (3 membres)
    # ------------------------------------------------------------------
    def _accueil(self):
        self._clear()
        conteneur = tk.Frame(self, bg=COULEURS["fond"])
        conteneur.pack(fill="both", expand=True, padx=30, pady=20)

        ttk.Label(conteneur, text="RPG RUNEQUEST",
                  style="Titre.TLabel").pack(pady=(5, 2))
        ttk.Label(conteneur, text="Formez votre équipe de 3 aventuriers",
                  style="TLabel").pack(pady=(0, 15))

        self.ents_nom = []
        self.cbs_classe = []
        # Suggestions : Guerrier, Prêtre, Mage
        suggestions = [Classes.GUERRIER, Classes.PRETRE, Classes.MAGE]
        classes = list(MODIFICATEURS_CLASSE.keys())

        for i in range(3):
            bloc = ttk.LabelFrame(conteneur, text=f"Membre {i + 1}")
            bloc.pack(fill="x", pady=5)
            ttk.Label(bloc, text="Nom :").grid(row=0, column=0, sticky="w", padx=5, pady=5)
            ent = ttk.Entry(bloc, width=20)
            ent.grid(row=0, column=1, padx=5, pady=5)
            ent.insert(0, f"Aventurier{i + 1}")
            ttk.Label(bloc, text="Classe :").grid(row=0, column=2, sticky="w", padx=5)
            cb = ttk.Combobox(bloc, values=classes, state="readonly", width=15)
            cb.set(suggestions[i])
            cb.grid(row=0, column=3, padx=5, pady=5)
            self.ents_nom.append(ent)
            self.cbs_classe.append(cb)

        ttk.Button(conteneur, text="Former l'équipe !",
                   command=self._former_equipe).pack(pady=15)

    def _former_equipe(self):
        membres = []
        for i in range(3):
            nom = self.ents_nom[i].get().strip() or f"Aventurier{i + 1}"
            classe = self.cbs_classe[i].get()
            membres.append(creer_personnage(nom, classe))
        self.equipe = Equipe(membres=membres)
        self._fiche()

    # ------------------------------------------------------------------
    # FICHE D'ÉQUIPE
    # ------------------------------------------------------------------
    def _fiche(self):
        self._clear()
        self.donjon = None
        self.donjon_combat = False

        principal = ttk.Frame(self, padding=10)
        principal.pack(fill="both", expand=True)
        ttk.Label(principal, text="Votre équipe", style="Titre.TLabel").pack(anchor="w")

        nb = ttk.Notebook(principal)
        nb.pack(fill="both", expand=True, pady=10)
        for m in self.equipe.membres:
            onglet = ttk.Frame(nb)
            nb.add(onglet, text=f"{m.nom} ({m.classe})")
            self._onglet_membre(onglet, m)

        boutons = ttk.Frame(principal)
        boutons.pack(fill="x", pady=10)
        ttk.Button(boutons, text="⚔ Combat rapide",
                   command=self._combat_rapide).pack(side="left", padx=5)
        ttk.Button(boutons, text="🗝 Explorer un donjon",
                   command=self._lancer_donjon).pack(side="left", padx=5)
        ttk.Button(boutons, text="🎒 Inventaire équipe",
                   command=self._inventaire_communa).pack(side="left", padx=5)
        ttk.Button(boutons, text="Rejouer", command=self._accueil).pack(side="left", padx=5)

    def _onglet_membre(self, parent, p: Personnage):
        haut = ttk.Frame(parent)
        haut.pack(fill="x", padx=8, pady=5)
        icone = tk.Canvas(haut, width=56, height=56, highlightthickness=0,
                          bg=COULEURS["panneau"])
        icone.pack(side="left", padx=(0, 10))
        peindre_iconne(icone, icone_pour_personnage(p), 0, 0, 56)
        infos = ttk.Frame(haut)
        infos.pack(side="left", fill="x", expand=True)
        ttk.Label(infos, text=f"{p.nom} — Niveau {p.niveau}",
                  style="Header.TLabel").pack(anchor="w")
        ttk.Label(infos, text=f"XP : {p.xp}/{p.seuil_niveau()}").pack(anchor="w")
        ttk.Label(infos, text=(
            f"FOR:{p.FOR} CON:{p.CON} SIZ:{p.SIZ} DEX:{p.DEX} "
            f"INT:{p.INT} POW:{p.POW} CHA:{p.CHA}")).pack(anchor="w")
        ttk.Label(infos, text=(
            f"PV : {p.PV}/{p.PV_max}   MP : {p.MP}/{p.MP_max}   "
            f"Protection : {p.protection_totale()}   Esquive : +{p.bonus_esquive_total()}"
        )).pack(anchor="w", pady=3)
        eqs = []
        if p.arme_eq is not None:
            eqs.append(f"Arme : {p.arme_eq.nom}")
        if p.armure_eq is not None:
            eqs.append(f"Armure : {p.armure_eq.nom}")
        if p.gant_eq is not None:
            eqs.append(f"Gants : {p.gant_eq.nom}")
        if eqs:
            ttk.Label(infos, text="Équipé : " + " | ".join(eqs),
                      style="Header.TLabel").pack(anchor="w")

        tv = ttk.Treeview(parent, columns=("val",), show="tree headings", height=8)
        tv.heading("#0", text="Compétence")
        tv.heading("val", text="%")
        tv.column("val", width=60, anchor="center")
        for nom, val in sorted(p.competences.items()):
            tv.insert("", "end", text=nom, values=(val,))
        tv.pack(fill="both", expand=True, padx=8, pady=5)

        eq = f"Armes : {', '.join(f'{a.nom} ({a.degats})' for a in p.armes)}"
        ttk.Label(parent, text=eq).pack(anchor="w", padx=8)
        if p.sortileges:
            sorts = ", ".join(f"{s.nom} (MP {s.cout_pow})" for s in p.sortileges)
            ttk.Label(parent, text=f"Sortilèges : {sorts}").pack(anchor="w", padx=8)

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
        self.combat = Combat(self.equipe.membres, self.ennemis,
                             inventaire=self.equipe.inventaire)
        self.heros_a_jouer = self.combat.heroes_vivants()
        self._ecran_combat()
        self._log("Des monstres surgissent de l'ombre!")

    # ------------------------------------------------------------------
    # DONJON
    # ------------------------------------------------------------------
    def _lancer_donjon(self):
        self.donjon = Donjon(self.equipe.niveau_max())
        self._etape_donjon()

    def _etape_donjon(self):
        self._clear()
        if self.donjon.termine():
            messagebox.showinfo("Donjon terminé",
                                "🎉 DONJON TERMINÉ!\nVotre équipe en ressort vivante et plus forte!")
            self._fiche()
            return

        salle = self.donjon.salle_courante()
        principal = ttk.Frame(self, padding=15)
        principal.pack(fill="both", expand=True)

        ttk.Label(principal, text=f"Donjon — Salle {self.donjon.index + 1}/{len(self.donjon.salles)}",
                  style="Titre.TLabel").pack(anchor="w")
        ttk.Label(principal, text=salle.description,
                  style="Header.TLabel").pack(anchor="w", pady=10)

        # Carte du donjon
        self.map_canvas = tk.Canvas(principal, height=64, bg=COULEURS["fond"],
                                    highlightthickness=0)
        self.map_canvas.pack(fill="x", pady=(0, 5))
        self.map_canvas.bind("<Configure>", lambda e: self._dessiner_carte_donjon())
        self._dessiner_carte_donjon()

        ttk.Label(principal, text="Journal :", style="Header.TLabel").pack(anchor="w")
        self.journal = scrolledtext.ScrolledText(
            principal, height=12, bg=COULEURS["fond"],
            fg=COULEURS["texte"], insertbackground=COULEURS["texte"],
            font=("Consolas", 9), wrap="word")
        self.journal.pack(fill="both", expand=True, pady=5)
        self.journal.configure(state="disabled")

        actions = ttk.Frame(principal)
        actions.pack(fill="x", pady=5)

        if salle.type in (TYPE_COMBAT, TYPE_BOSS):
            self.ennemis = salle.monstres
            self.combat = Combat(self.equipe.membres, self.ennemis,
                                 inventaire=self.equipe.inventaire)
            self.donjon_combat = True
            ttk.Button(actions, text="⚔ Affronter!",
                       command=self._combat_donjon).pack(side="left", padx=5)
            self._log("Des monstres vous attaquent!")
        elif salle.type == TYPE_TREASURE:
            ttk.Button(actions, text="🎁 Ouvrir le coffre",
                       command=lambda: self._salle_simple(ouvrir_coffre)).pack(side="left", padx=5)
        elif salle.type == TYPE_PIEGE:
            ttk.Button(actions, text="💣 Désamorcer le piège",
                       command=lambda: self._salle_simple(defuser_piege)).pack(side="left", padx=5)

        ttk.Button(actions, text="🏃 Quitter le donjon",
                   style="Danger.TButton",
                   command=self._fiche).pack(side="right", padx=5)

    def _combat_donjon(self):
        self.heros_a_jouer = self.combat.heroes_vivants()
        self._ecran_combat()

    def _salle_simple(self, fonction):
        if self.equipe.est_terminee():
            self._fiche()
            return
        if fonction is ouvrir_coffre:
            self._log(fonction(self.equipe, self.donjon.salle_courante()))
        else:
            self._log(fonction(self.equipe.premier_vivant()))
        if self.equipe.est_terminee():
            messagebox.showinfo("Fin", "Votre équipe est à terre... FIN.")
            self._fiche()
            return
        for h in self.equipe.membres:
            self._choisir_amelioration(h)
        self.donjon.avancer()
        self._etape_donjon()

    # ------------------------------------------------------------------
    # ÉCRAN DE COMBAT
    # ------------------------------------------------------------------
    def _ecran_combat(self):
        self._clear()
        principal = ttk.Frame(self, padding=10)
        principal.pack(fill="both", expand=True)

        titre = "Combat — Équipe de 3"
        if self.donjon_combat and self.donjon and not self.donjon.termine():
            titre += f" — Donjon salle {self.donjon.index + 1}/{len(self.donjon.salles)}"
        ttk.Label(principal, text=titre, style="Titre.TLabel").pack(anchor="w")

        # Carte du donjon (progression des salles)
        if self.donjon_combat and self.donjon and not self.donjon.termine():
            self.map_canvas = tk.Canvas(principal, height=64, bg=COULEURS["fond"],
                                        highlightthickness=0)
            self.map_canvas.pack(fill="x", pady=(0, 5))
            self.map_canvas.bind("<Configure>",
                                 lambda e: self._dessiner_carte_donjon())
            self._dessiner_carte_donjon()

        # Carte de bataille : arène avec icônes des combattants
        self.battle_canvas = tk.Canvas(principal, height=200, bg="#2a2138",
                                       highlightthickness=0)
        self.battle_canvas.pack(fill="both", expand=True, pady=5)
        self.battle_canvas.bind("<Configure>", lambda e: self._dessiner_bataille())

        ttk.Label(principal, text="Journal :", style="Header.TLabel").pack(anchor="w")
        self.journal = scrolledtext.ScrolledText(
            principal, height=10, bg=COULEURS["fond"],
            fg=COULEURS["texte"], insertbackground=COULEURS["texte"],
            font=("Consolas", 9), wrap="word")
        self.journal.pack(fill="both", expand=True, pady=5)
        self.journal.configure(state="disabled")

        # Contrôles : héros actif, action, cible
        controles = ttk.LabelFrame(principal, text="Votre action")
        controles.pack(fill="x", pady=5)

        self.lbl_hero_actif = ttk.Label(controles, text="", style="Header.TLabel")
        self.lbl_hero_actif.grid(row=0, column=0, columnspan=4, sticky="w", padx=5, pady=3)

        ttk.Label(controles, text="Action :").grid(row=1, column=0, sticky="w", padx=5, pady=3)
        self.cb_action = ttk.Combobox(controles, state="readonly", width=50)
        self.cb_action.grid(row=1, column=1, columnspan=2, padx=5, pady=3, sticky="we")
        self.cb_action.bind("<<ComboboxSelected>>", self._maj_cibles)

        ttk.Label(controles, text="Cible :").grid(row=2, column=0, sticky="w", padx=5, pady=3)
        self.cb_cible = ttk.Combobox(controles, state="readonly", width=25)
        self.cb_cible.grid(row=2, column=1, padx=5, pady=3, sticky="w")

        ttk.Button(controles, text="▶ Jouer",
                   command=self._jouer_tour).grid(row=1, column=3, padx=10)
        ttk.Button(controles, text="🏃 Fuir",
                   style="Danger.TButton",
                   command=self._fuir).grid(row=2, column=3, padx=5)
        controles.columnconfigure(1, weight=1)
        controles.columnconfigure(2, weight=1)

        self._rafraichir_combat()
        self._maj_controles()

    def _rafraichir_combat(self):
        if hasattr(self, "battle_canvas"):
            self._dessiner_bataille()
        if hasattr(self, "map_canvas"):
            self._dessiner_carte_donjon()

    def _dessiner_bataille(self):
        """Dessine l'arène : pavés de donjon, héros à gauche, monstres à droite."""
        c = self.battle_canvas
        c.delete("all")
        w = max(c.winfo_width(), 600)
        h = max(c.winfo_height(), 200)
        # Pavés de sol
        for row in range(0, h, 34):
            offset = 36 if (row // 34) % 2 else 0
            for col in range(-72, w, 72):
                x0 = col + offset
                c.create_rectangle(x0, row, x0 + 68, row + 30,
                                   outline="#3a2f4a", width=1)
        # Séparateur central
        c.create_line(w / 2, 8, w / 2, h - 8, fill="#4a3f5a", width=2)
        c.create_text(w / 2, 12, text="⚔", fill="#4a3f5a",
                      font=("TkDefaultFont", 14))
        self._placers_combattants(c, self.equipe.membres, cote="hero")
        self._placers_combattants(c, self.ennemis, cote="monstre")

    def _placers_combattants(self, c, liste, cote):
        """Dispose les combattants en lignes : icône + infos côte à côte.
        Chaque combattant est centré dans sa cellule verticale : les blocs
        ne se chevauchent jamais et restent dans le canvas."""
        n = len(liste)
        if n == 0:
            return
        h = max(self.battle_canvas.winfo_height(), 200)
        w = max(self.battle_canvas.winfo_width(), 600)
        pas = min(64, h / n)
        marge = (h - pas * n) / 2
        hero_cote = cote == "hero"
        if hero_cote:
            x_ic, x_tx, ancre_haut = 46, 74, "nw"
        else:
            x_ic, x_tx, ancre_haut = w - 46, w - 74, "ne"
        mode = "normal" if pas >= 40 else ("compact" if pas >= 28 else "mini")
        for i, p in enumerate(liste):
            mort = p.PV <= 0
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
            haut = int(cellule_haut + (pas - bloc_h) / 2)
            y = haut + taille // 2
            peindre_iconne(c, icone_pour_personnage(p),
                           x_ic - taille // 2, haut, taille)
            if mort:
                r = max(6, taille // 2 - 4)
                c.create_line(x_ic - r, y - r, x_ic + r, y + r,
                              fill="#e74c3c", width=3)
                c.create_line(x_ic - r, y + r, x_ic + r, y - r,
                              fill="#e74c3c", width=3)
            couleur = "#e74c3c" if cote == "monstre" else "#2ecc71"
            if mort:
                couleur = "#888888"
            c.create_text(x_tx, haut, text=p.nom, fill=couleur, anchor=ancre_haut,
                          font=("Segoe UI", 9, "bold"))
            if mode == "mini":
                continue
            by = haut + 16
            if mort:
                c.create_text(x_tx, by, text="À TERRE", fill="#e74c3c",
                              anchor=ancre_haut, font=("Segoe UI", 8, "bold"))
                continue
            bw = 80
            ratio = max(0, p.PV) / p.PV_max
            x0 = x_tx if hero_cote else x_tx - bw
            c.create_rectangle(x0, by, x0 + bw, by + 7,
                               fill="#1a1a2e", outline="#555566")
            c.create_rectangle(x0 + 1, by + 1, x0 + 1 + (bw - 2) * ratio, by + 6,
                               fill="#2ecc71" if hero_cote else "#e74c3c")
            if mode == "normal":
                c.create_text(x_tx, by + 10, text=f"{p.PV}/{p.PV_max} PV  MP {p.MP}",
                              fill="#eaeaea", anchor=ancre_haut,
                              font=("Segoe UI", 8))

    def _dessiner_carte_donjon(self):
        """Bandeau des salles du donjon avec la position courante surlignée."""
        if not self.donjon:
            return
        c = self.map_canvas
        c.delete("all")
        salles = self.donjon.salles
        n = len(salles)
        w = max(c.winfo_width(), 600)
        pas = w / (n + 1)
        y = 32
        for i, s in enumerate(salles):
            x = pas * (i + 1)
            courante = i == self.donjon.index
            faite = i < self.donjon.index
            couleur = "#f1c40f" if courante else ("#2ecc71" if faite else "#555566")
            rayon = 15 if courante else 11
            if i < n - 1:
                c.create_line(x + rayon, y, pas * (i + 2) - rayon, y,
                              fill="#555566", width=2)
            c.create_oval(x - rayon, y - rayon, x + rayon, y + rayon,
                          fill=couleur, outline="#1a1a2e", width=2)
            self._icone_salle(c, s.type, x, y, 8 if courante else 6,
                              "#1a1a2e" if courante else "#eaeaea")
        c.create_text(8, 8, text=f"Salle {self.donjon.index + 1}/{n}", anchor="w",
                      fill="#eaeaea", font=("Segoe UI", 9))

    def _icone_salle(self, c, type_salle, x, y, r, couleur):
        """Pictogramme dessiné pour le type de salle."""
        if type_salle == TYPE_COMBAT:
            # Épées croisées
            c.create_line(x - r, y - r, x + r, y + r, fill=couleur, width=2)
            c.create_line(x - r, y + r, x + r, y - r, fill=couleur, width=2)
        elif type_salle == TYPE_TREASURE:
            # Coffre
            c.create_rectangle(x - r, y - r // 2, x + r, y + r,
                               outline=couleur, width=2)
            c.create_line(x - r, y - r // 2, x + r, y - r // 2, fill=couleur, width=2)
        elif type_salle == TYPE_PIEGE:
            # Triangle d'avertissement
            c.create_polygon(x, y - r, x - r, y + r, x + r, y + r,
                             outline=couleur, width=2)
            c.create_text(x, y + r // 3, text="!", fill=couleur,
                          font=("TkDefaultFont", 8, "bold"))
        else:  # boss : couronne
            c.create_polygon(x - r, y + r // 2, x - r, y - r // 2, x - r // 2, y,
                             x, y - r, x + r // 2, y, x + r, y - r // 2, x + r, y + r // 2,
                             outline=couleur, width=2)

    def _carte_combattant(self, parent, p: Personnage, ennemi: bool):
        carte = ttk.Frame(parent)
        carte.pack(fill="x", pady=5)

        # Icône du personnage ou du monstre
        icone = tk.Canvas(carte, width=48, height=48, highlightthickness=0,
                          bg=COULEURS["panneau"])
        icone.pack(side="left", padx=(2, 8))
        peindre_iconne(icone, icone_pour_personnage(p), 0, 0, 48)

        infos = ttk.Frame(carte)
        infos.pack(side="left", fill="x", expand=True)

        couleur = COULEURS["rouge"] if ennemi else COULEURS["vert"]
        nom = ttk.Label(infos, text=f"{p.nom} (Niv. {p.niveau})",
                        font=("Segoe UI", 11, "bold"), foreground=couleur)
        nom.pack(anchor="w")

        if p.PV <= 0:
            ttk.Label(infos, text="À TERRE", foreground=COULEURS["rouge"],
                      font=("Segoe UI", 10, "bold")).pack(anchor="w")
            return

        ttk.Label(infos, text=f"PV {p.PV}/{p.PV_max}   MP {p.MP}/{p.MP_max}"
                  ).pack(anchor="w")
        prog = ttk.Progressbar(infos, maximum=p.PV_max, value=max(0, p.PV),
                               length=200)
        prog.pack(fill="x", pady=2)

    def _log(self, message: str):
        self.journal.configure(state="normal")
        self.journal.insert("end", message + "\n")
        self.journal.see("end")
        self.journal.configure(state="disabled")

    # ------------------------------------------------------------------
    # CONTRÔLES DE COMBAT
    # ------------------------------------------------------------------
    def _maj_controles(self):
        if not self.heros_a_jouer:
            return
        hero = self.heros_a_jouer[0]
        self.lbl_hero_actif.config(text=f"À vous : {hero.nom} ({hero.classe})")
        self._actions_courantes = self.combat.actions_disponibles(hero)
        self.cb_action["values"] = [a["label"] for a in self._actions_courantes]
        self.cb_action.current(0)
        self._maj_cibles()

    def _maj_cibles(self, event=None):
        idx = self.cb_action.current()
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
        self.cb_cible["values"] = [f"{p.nom} ({p.PV} PV)" for p in self._cibles_courantes]
        self.cb_cible.config(state="readonly" if self._cibles_courantes else "disabled")
        if self._cibles_courantes:
            self.cb_cible.current(0)

    def _jouer_tour(self):
        if not self.combat or self.combat.est_fini() or not self.heros_a_jouer:
            return
        hero = self.heros_a_jouer[0]
        idx = self.cb_action.current()
        if idx < 0 or idx >= len(self._actions_courantes):
            return
        action = self._actions_courantes[idx]
        if not action["disponible"]:
            messagebox.showwarning("Action impossible", "Ressources insuffisantes!")
            return

        cible = None
        if self._cibles_courantes:
            idx_c = self.cb_cible.current()
            cible = (self._cibles_courantes[idx_c]
                     if 0 <= idx_c < len(self._cibles_courantes)
                     else self._cibles_courantes[0])

        niveaux_avant = {id(h): h.niveau for h in self.equipe.membres}
        for m in self.combat.jouer_action_hero(hero, action, cible):
            self._log(m)
        self.heros_a_jouer.pop(0)

        # Tous les héros ont agi : les ennemis ripostent
        if not self.heros_a_jouer and not self.combat.est_fini():
            for m in self.combat.tour_ennemis():
                self._log(m)
            self.combat.fin_manche()
            self.heros_a_jouer = self.combat.heroes_vivants()

        self._rafraichir_combat()

        for h in self.equipe.membres:
            if h.niveau > niveaux_avant.get(id(h), h.niveau):
                self._log(f"★ {h.nom} PASSE AU NIVEAU {h.niveau}! ★")
                self._choisir_amelioration(h)

        if self.combat.est_fini():
            self._log("")
            self._log("=== " + self.combat.resultat() + " ===")
            if not self.combat.heroes_vivants():
                messagebox.showinfo("Défaite", "Votre équipe est à terre... FIN.")
                self._fiche()
            elif self.donjon_combat:
                self.donjon.avancer()
                for h in self.equipe.membres:
                    self._choisir_amelioration(h)
                self._etape_donjon()
            else:
                messagebox.showinfo("Fin du combat", self.combat.resultat())
                self._fiche()
        else:
            self._maj_controles()

    def _fuir(self):
        if messagebox.askyesno("Fuite", "Voulez-vous fuir le combat?"):
            self._fiche()

    # ------------------------------------------------------------------
    # CHOIX D'AMÉLIORATION (level up)
    # ------------------------------------------------------------------
    def _choisir_amelioration(self, hero: Personnage):
        if hero.ameliorations_en_attente <= 0:
            return
        fen = tk.Toplevel(self)
        fen.title(f"Amélioration — {hero.nom}")
        fen.configure(bg=COULEURS["fond"])
        fen.resizable(False, False)

        ttk.Label(fen, text=f"★ {hero.nom} — Niveau {hero.niveau} ! ★\n"
                  "Choisissez une compétence à améliorer (+1D6) :",
                  style="Header.TLabel").pack(pady=12)

        cb = ttk.Combobox(fen, values=sorted(hero.competences.keys()),
                          state="readonly", width=25)
        cb.current(0)
        cb.pack(pady=5)

        def valider():
            nom = cb.get()
            ok, avant, apres = hero.choisir_amelioration(nom)
            if ok:
                self._log(f"★ {hero.nom} : {nom} {avant}% → {apres}% ★")
            fen.destroy()
            if hasattr(self, "battle_canvas"):
                self._rafraichir_combat()
            self._choisir_amelioration(hero)

        ttk.Button(fen, text="Améliorer", command=valider).pack(pady=12)

    # ------------------------------------------------------------------
    def _inventaire_communa(self):
        """Fenêtre de l'inventaire COMMUN à toute l'équipe."""
        fen = tk.Toplevel(self)
        fen.title("Inventaire équipe")
        fen.configure(bg=COULEURS["fond"])
        fen.geometry("650x420")

        ttk.Label(fen, text="Inventaire COMMUN — choisissez le membre "
                  "qui doit équiper ou utiliser l'objet :",
                  style="Header.TLabel").pack(pady=8)

        liste = tk.Listbox(fen, font=("Consolas", 10))
        liste.pack(fill="both", expand=True, padx=10, pady=5)
        for eq in self.equipe.inventaire:
            liste.insert("end", desc_obj_eq(eq))
        if not self.equipe.inventaire:
            liste.insert("end", "(inventaire vide)")
        if self.equipe.inventaire:
            liste.selection_set(0)

        sel = ttk.Frame(fen)
        sel.pack(fill="x", padx=10, pady=5)
        ttk.Label(sel, text="Membre :").pack(side="left")
        cb = ttk.Combobox(sel, state="readonly", width=32,
                          values=[f"{m.nom} ({m.classe}, FOR {m.FOR})"
                                  for m in self.equipe.membres])
        cb.current(0)
        cb.pack(side="left", padx=5)

        def action():
            selection = liste.curselection()
            idx_m = cb.current()
            if not selection or idx_m < 0:
                return
            eq = self.equipe.inventaire[selection[0]]
            membre = self.equipe.membres[idx_m]
            if eq.type == "conso":
                msg = self.equipe.utiliser_conso(membre, eq.nom)
            else:
                msg = self.equipe.equiper(membre, eq.nom)
            messagebox.showinfo("Inventaire", msg)
            fen.destroy()
            self._fiche()

        ttk.Button(fen, text="Équiper / Utiliser", command=action).pack(pady=8)

    def _clear(self):
        for w in self.winfo_children():
            w.destroy()


if __name__ == "__main__":
    app = RPGApp()
    app.mainloop()
