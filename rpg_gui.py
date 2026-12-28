#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RPG RuneQuest — Interface graphique (tkinter)
Lancez avec: python3 rpg_gui.py
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import random

from rpg_runequest import (
    Classes, MODIFICATEURS_CLASSE, BESTIAIRE, Arme, Sortilege, Personnage,
    Combat, Donjon, Salle, creer_personnage, creer_monstre,
    ouvrir_coffre, defuser_piege,
    TYPE_COMBAT, TYPE_TREASURE, TYPE_PIEGE, TYPE_BOSS,
)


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
        self.title("RPG RuneQuest")
        self.geometry("900x650")
        self.configure(bg=COULEURS["fond"])

        self.hero: Personnage | None = None
        self.ennemis: list[Personnage] = []
        self.combat: Combat | None = None
        self.donjon: Donjon | None = None
        self.donjon_combat = False  # le combat en cours appartient-il au donjon ?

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
    # ÉCRAN D'ACCUEIL / CRÉATION
    # ------------------------------------------------------------------
    def _accueil(self):
        self._clear()
        conteneur = tk.Frame(self, bg=COULEURS["fond"])
        conteneur.pack(fill="both", expand=True, padx=40, pady=40)

        ttk.Label(conteneur, text="RPG RUNEQUEST",
                  style="Titre.TLabel").pack(pady=(20, 5))
        ttk.Label(conteneur, text="Jeu de rôle au tour par tour",
                  style="TLabel").pack(pady=(0, 30))

        form = ttk.Frame(conteneur)
        form.pack(pady=10)

        ttk.Label(form, text="Nom :").grid(row=0, column=0, sticky="w", pady=5)
        self.ent_nom = ttk.Entry(form, width=25)
        self.ent_nom.grid(row=0, column=1, pady=5, padx=5)
        self.ent_nom.insert(0, "Aventurier")

        ttk.Label(form, text="Classe :").grid(row=1, column=0, sticky="w", pady=5)
        self.cb_classe = ttk.Combobox(
            form, values=list(MODIFICATEURS_CLASSE.keys()),
            state="readonly", width=22)
        self.cb_classe.current(0)
        self.cb_classe.grid(row=1, column=1, pady=5, padx=5)

        ttk.Button(conteneur, text="Créer mon personnage",
                   command=self._creer_hero).pack(pady=20)

        ttk.Label(conteneur, text="Faites des rolls 3D6 pour vos caractéristiques!",
                  style="TLabel").pack(pady=10)

    def _creer_hero(self):
        nom = self.ent_nom.get().strip() or "Aventurier"
        classe = self.cb_classe.get()
        self.hero = creer_personnage(nom, classe)
        self._fiche()

    # ------------------------------------------------------------------
    # FICHE DE PERSONNAGE
    # ------------------------------------------------------------------
    def _fiche(self):
        self._clear()
        self.donjon = None
        self.donjon_combat = False
        p = self.hero

        principal = ttk.Frame(self, padding=15)
        principal.pack(fill="both", expand=True)

        ttk.Label(principal, text=f"{p.nom} — {p.classe} — Niveau {p.niveau}",
                  style="Titre.TLabel").pack(anchor="w")

        # Caractéristiques
        car = ttk.Frame(principal)
        car.pack(fill="x", pady=10)
        for i, (nom, val) in enumerate([
            ("FOR", p.FOR), ("CON", p.CON), ("SIZ", p.SIZ), ("DEX", p.DEX),
            ("INT", p.INT), ("POW", p.POW), ("CHA", p.CHA),
        ]):
            ttk.Label(car, text=nom, style="Header.TLabel").grid(
                row=0, column=i * 2, padx=(10, 2))
            ttk.Label(car, text=str(val)).grid(row=0, column=i * 2 + 1)

        # PV / MP / XP
        stats = ttk.Frame(principal)
        stats.pack(fill="x", pady=5)
        ttk.Label(stats, text=f"PV : {p.PV}/{p.PV_max}").pack(side="left", padx=10)
        ttk.Label(stats, text=f"MP : {p.MP}/{p.MP_max}").pack(side="left", padx=10)
        ttk.Label(stats, text=f"Armure : {p.armure}").pack(side="left", padx=10)
        ttk.Label(stats, text=f"XP : {p.xp}/{p.seuil_niveau()}",
                  foreground=COULEURS["or"]).pack(side="left", padx=10)

        nb = ttk.Notebook(principal)
        nb.pack(fill="both", expand=True, pady=10)

        # Onglet compétences
        ong_comp = ttk.Frame(nb)
        nb.add(ong_comp, text="Compétences")
        tv = ttk.Treeview(ong_comp, columns=("val",), show="tree headings", height=10)
        tv.heading("#0", text="Compétence")
        tv.heading("val", text="%")
        tv.column("val", width=60, anchor="center")
        for nom, val in sorted(p.competences.items()):
            tv.insert("", "end", text=nom, values=(val,))
        tv.pack(fill="both", expand=True, padx=5, pady=5)

        # Onglet équipement
        ong_eq = ttk.Frame(nb)
        nb.add(ong_eq, text="Équipement")
        tv2 = ttk.Treeview(ong_eq, columns=("degats", "comp"), height=6)
        tv2.heading("#0", text="Arme")
        tv2.heading("degats", text="Dégâts")
        tv2.heading("comp", text="Comp %")
        for arme in p.armes:
            tv2.insert("", "end", text=arme.nom, values=(arme.degats,
                          p.competance_arme(arme)))
        tv2.pack(fill="x", padx=5, pady=5)
        if p.sortileges:
            ttk.Label(ong_eq, text="Sortilèges :", style="Header.TLabel").pack(anchor="w", padx=5)
            for s in p.sortileges:
                ttk.Label(ong_eq, text=f"  {s.nom} (MP: {s.cout_pow})").pack(anchor="w", padx=15)

        # Boutons
        boutons = ttk.Frame(principal)
        boutons.pack(fill="x", pady=10)
        ttk.Button(boutons, text="⚔ Combat rapide",
                   command=self._combat_rapide).pack(side="left", padx=5)
        ttk.Button(boutons, text="🗝 Explorer un donjon",
                   command=self._lancer_donjon).pack(side="left", padx=5)
        ttk.Button(boutons, text="Rejouer", command=self._accueil).pack(side="left", padx=5)

    # ------------------------------------------------------------------
    # COMBAT RAPIDE (bestiaire aléatoire)
    # ------------------------------------------------------------------
    def _combat_rapide(self):
        self.donjon = None
        self.donjon_combat = False
        self.ennemis = [creer_monstre(random.choice(list(BESTIAIRE.keys())))
                        for _ in range(2)]
        self.combat = Combat([self.hero], self.ennemis)
        self._ecran_combat()
        self._log("Des monstres surgissent de l'ombre!")

    # ------------------------------------------------------------------
    # DONJON
    # ------------------------------------------------------------------
    def _lancer_donjon(self):
        self.donjon = Donjon(self.hero.niveau)
        self._etape_donjon()

    def _etape_donjon(self):
        """Affiche ou résout la salle courante du donjon."""
        self._clear()
        if self.donjon.termine():
            messagebox.showinfo("Donjon terminé",
                                "🎉 DONJON TERMINÉ!\nVous en ressortez vivant et plus fort!")
            self._fiche()
            return

        salle = self.donjon.salle_courante()
        principal = ttk.Frame(self, padding=15)
        principal.pack(fill="both", expand=True)

        ttk.Label(principal, text=f"Donjon — Salle {self.donjon.index + 1}/{len(self.donjon.salles)}",
                  style="Titre.TLabel").pack(anchor="w")
        ttk.Label(principal, text=salle.description,
                  style="Header.TLabel").pack(anchor="w", pady=10)

        # Journal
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
            self.combat = Combat([self.hero], self.ennemis)
            self.donjon_combat = True
            ttk.Button(actions, text="⚔ Affronter!",
                       command=self._combat_donjon).pack(side="left", padx=5)
            self._log("Des monstres vous attaquent!")
        elif salle.type == TYPE_TREASURE:
            ttk.Button(actions, text="🎁 Ouvrir le coffre",
                       command=lambda: self._salle_simple(ouvrir_coffre(self.hero))).pack(side="left", padx=5)
        elif salle.type == TYPE_PIEGE:
            ttk.Button(actions, text="💣 Désamorcer le piège",
                       command=lambda: self._salle_simple(defuser_piege(self.hero))).pack(side="left", padx=5)

        ttk.Button(actions, text="🏃 Quitter le donjon",
                   style="Danger.TButton",
                   command=self._fiche).pack(side="right", padx=5)

    def _combat_donjon(self):
        self._ecran_combat()

    def _salle_simple(self, resultat: str):
        """Résout une salle trésor/piège et affiche le résultat."""
        self._log(resultat)
        if self.hero.PV <= 0:
            messagebox.showinfo("Fin", "Le piège vous a tué... FIN.")
            self._fiche()
            return
        self._choisir_amelioration()
        self.donjon.avancer()
        self._etape_donjon()

    # ------------------------------------------------------------------
    # ÉCRAN DE COMBAT (partagé combat rapide + donjon)
    # ------------------------------------------------------------------
    def _ecran_combat(self):
        self._clear()
        principal = ttk.Frame(self, padding=10)
        principal.pack(fill="both", expand=True)

        titre = f"Tour {self.combat.tour + 1}"
        if self.donjon_combat and self.donjon and not self.donjon.termine():
            titre += f" — Donjon salle {self.donjon.index + 1}/{len(self.donjon.salles)}"
        ttk.Label(principal, text=titre, style="Titre.TLabel").pack(anchor="w")

        # Zone de combat : héros à gauche, ennemis à droite
        zone = ttk.Frame(principal)
        zone.pack(fill="both", expand=True, pady=10)

        gauche = ttk.LabelFrame(zone, text="Vos héros")
        gauche.pack(side="left", fill="both", expand=True, padx=5)
        droite = ttk.LabelFrame(zone, text="Ennemis")
        droite.pack(side="right", fill="both", expand=True, padx=5)

        self.zone_heroes = ttk.Frame(gauche)
        self.zone_heroes.pack(fill="both", expand=True, padx=5, pady=5)
        self.zone_ennemis = ttk.Frame(droite)
        self.zone_ennemis.pack(fill="both", expand=True, padx=5, pady=5)

        # Journal de combat
        ttk.Label(principal, text="Journal :", style="Header.TLabel").pack(anchor="w")
        self.journal = scrolledtext.ScrolledText(
            principal, height=12, bg=COULEURS["fond"],
            fg=COULEURS["texte"], insertbackground=COULEURS["texte"],
            font=("Consolas", 9), wrap="word")
        self.journal.pack(fill="both", expand=True, pady=5)
        self.journal.configure(state="disabled")

        # Contrôles : choix de l'action et de la cible
        controles = ttk.LabelFrame(principal, text="Votre action")
        controles.pack(fill="x", pady=5)

        ttk.Label(controles, text="Action :").grid(row=0, column=0, sticky="w", padx=5, pady=3)
        self.cb_action = ttk.Combobox(controles, state="readonly", width=55)
        self.cb_action.grid(row=0, column=1, padx=5, pady=3, sticky="we")

        ttk.Label(controles, text="Cible :").grid(row=1, column=0, sticky="w", padx=5, pady=3)
        self.cb_cible = ttk.Combobox(controles, state="readonly", width=25)
        self.cb_cible.grid(row=1, column=1, padx=5, pady=3, sticky="w")

        ttk.Button(controles, text="▶ Jouer le tour",
                   command=self._jouer_tour).grid(row=0, column=2, rowspan=2, padx=10)
        ttk.Button(controles, text="🏃 Fuir",
                   style="Danger.TButton",
                   command=self._fuir).grid(row=0, column=3, rowspan=2, padx=5)
        controles.columnconfigure(1, weight=1)

        self._rafraichir_combat()
        self._maj_controles()

    def _rafraichir_combat(self):
        for w in self.zone_heroes.winfo_children():
            w.destroy()
        for w in self.zone_ennemis.winfo_children():
            w.destroy()

        self._carte_combattant(self.zone_heroes, self.hero, False)
        for e in self.ennemis:
            self._carte_combattant(self.zone_ennemis, e, True)

    def _carte_combattant(self, parent, p: Personnage, ennemi: bool):
        carte = ttk.Frame(parent)
        carte.pack(fill="x", pady=5)

        couleur = COULEURS["rouge"] if ennemi else COULEURS["vert"]
        nom = ttk.Label(carte, text=f"{p.nom} (Niv. {p.niveau})",
                        font=("Segoe UI", 11, "bold"), foreground=couleur)
        nom.pack(anchor="w")

        if p.PV <= 0:
            ttk.Label(carte, text="À TERRE", foreground=COULEURS["rouge"],
                      font=("Segoe UI", 10, "bold")).pack(anchor="w")
            return

        ttk.Label(carte, text=f"PV {p.PV}/{p.PV_max}   MP {p.MP}/{p.MP_max}"
                  ).pack(anchor="w")
        prog = ttk.Progressbar(carte, maximum=p.PV_max, value=max(0, p.PV),
                               length=200)
        prog.pack(fill="x", pady=2)

    def _log(self, message: str):
        self.journal.configure(state="normal")
        self.journal.insert("end", message + "\n")
        self.journal.see("end")
        self.journal.configure(state="disabled")

    def _maj_controles(self):
        """Met à jour les listes d'actions et de cibles pour le prochain tour."""
        actions = self.combat.actions_disponibles(self.hero)
        self.cb_action["values"] = [a["label"] for a in actions]
        self.cb_action.current(0)
        vivants = self.combat.ennemis_vivants()
        self.cb_cible["values"] = [f"{e.nom} ({e.PV} PV)" for e in vivants]
        if vivants:
            self.cb_cible.current(0)

    def _jouer_tour(self):
        if not self.combat or self.combat.est_fini():
            return
        actions = self.combat.actions_disponibles(self.hero)
        idx = self.cb_action.current()
        if idx < 0 or idx >= len(actions):
            return
        action = actions[idx]
        if not action["disponible"]:
            messagebox.showwarning("Action impossible", "Ressources insuffisantes!")
            return

        cible = None
        if action.get("cible"):
            vivants = self.combat.ennemis_vivants()
            idx_c = self.cb_cible.current()
            cible = vivants[idx_c] if 0 <= idx_c < len(vivants) else vivants[0]

        niveaux_avant = self.hero.niveau
        for m in self.combat.jouer_action_hero(self.hero, action, cible):
            self._log(m)

        if not self.combat.est_fini():
            for m in self.combat.tour_ennemis():
                self._log(m)
            self.combat.fin_manche()

        self._rafraichir_combat()
        if not self.combat.est_fini():
            self._maj_controles()

        if self.hero.niveau > niveaux_avant:
            self._log(f"★ {self.hero.nom} PASSE AU NIVEAU {self.hero.niveau}! ★")
            self._choisir_amelioration()

        if self.combat.est_fini():
            self._log("")
            self._log("=== " + self.combat.resultat() + " ===")
            if self.hero.PV <= 0:
                messagebox.showinfo("Défaite", "Vous êtes à terre... FIN.")
                self._fiche()
            elif self.donjon_combat:
                # Victoire dans une salle de donjon : on avance
                self.donjon.avancer()
                self._choisir_amelioration()
                self._etape_donjon()
            else:
                messagebox.showinfo("Fin du combat", self.combat.resultat())
                self._fiche()

    def _fuir(self):
        if messagebox.askyesno("Fuite", "Voulez-vous fuir?"):
            if self.donjon_combat:
                self._log("Vous prenez la fuite hors du donjon!")
            self._fiche()

    # ------------------------------------------------------------------
    # CHOIX D'AMÉLIORATION (level up)
    # ------------------------------------------------------------------
    def _choisir_amelioration(self):
        """Fenêtre de choix d'une compétence à améliorer (+1D6) après un level up."""
        if self.hero.ameliorations_en_attente <= 0:
            return
        fen = tk.Toplevel(self)
        fen.title("Amélioration de compétence")
        fen.configure(bg=COULEURS["fond"])
        fen.resizable(False, False)

        ttk.Label(fen, text=f"★ Niveau {self.hero.niveau} ! ★\n"
                  "Choisissez une compétence à améliorer (+1D6) :",
                  style="Header.TLabel").pack(pady=12)

        cb = ttk.Combobox(fen, values=sorted(self.hero.competences.keys()),
                          state="readonly", width=25)
        cb.current(0)
        cb.pack(pady=5)

        def valider():
            nom = cb.get()
            ok, avant, apres = self.hero.choisir_amelioration(nom)
            if ok:
                self._log(f"★ {nom} améliorée : {avant}% → {apres}% ★")
            fen.destroy()
            if hasattr(self, "zone_heroes"):
                self._rafraichir_combat()
            self._choisir_amelioration()

        ttk.Button(fen, text="Améliorer", command=valider).pack(pady=12)

    # ------------------------------------------------------------------
    def _clear(self):
        for w in self.winfo_children():
            w.destroy()


if __name__ == "__main__":
    app = RPGApp()
    app.mainloop()
