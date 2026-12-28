#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RPG RuneQuest — Tour par tour
Un jeu de rôle au tour par tour inspiré des règles de RuneQuest (Chaosium).
"""

import random
import json
import os
from dataclasses import dataclass, field, asdict
from typing import List, Optional, Dict, Any


# ============================================================================
# CLASSES ET COMPÉTENCES RUNEQUEST
# ============================================================================

class Classes:
    """Classes de personnages RuneQuest."""
    GUERRIER = "Guerrier"
    VOYOU = "Voyou"
    PRETRE = "Prêtre"
    MAGE = "Mage"
    CHAMAN = "Chaman"
    MARCHAND = "Marchand"
    ARTISAN = "Artisan"


# Modificateurs de caractéristiques par classe (ajoutés à 3D6)
MODIFICATEURS_CLASSE = {
    Classes.GUERRIER: {"FOR": 3, "CON": 2, "SIZ": 0, "DEX": 1, "INT": -1, "POW": 0, "CHA": -1},
    Classes.VOYOU: {"FOR": 0, "CON": 0, "SIZ": 0, "DEX": 3, "INT": 1, "POW": -1, "CHA": 1},
    Classes.PRETRE: {"FOR": -1, "CON": 0, "SIZ": 0, "DEX": 0, "INT": 2, "POW": 3, "CHA": 2},
    Classes.MAGE: {"FOR": -2, "CON": -1, "SIZ": 0, "DEX": 0, "INT": 3, "POW": 3, "CHA": 0},
    Classes.CHAMAN: {"FOR": -1, "CON": 0, "SIZ": 0, "DEX": 1, "INT": 2, "POW": 3, "CHA": 1},
    Classes.MARCHAND: {"FOR": -1, "CON": 0, "SIZ": 0, "DEX": 1, "INT": 2, "POW": 0, "CHA": 3},
    Classes.ARTISAN: {"FOR": 1, "CON": 1, "SIZ": 0, "DEX": 2, "INT": 1, "POW": 0, "CHA": 0},
}

# Compétences de départ par classe
COMPETENCES_CLASSE = {
    Classes.GUERRIER: [
        ("Lance", 65), ("Epée", 60), ("Esquive", 60),
        ("Equitation", 40), ("Survie", 25), ("Tir à l'arc", 45),
    ],
    Classes.VOYOU: [
        ("Dague", 70), ("Esquive", 70), ("Fanfaronnerie", 55),
        ("Pistage", 50), ("Vol", 40), ("Salto arrière", 65),
    ],
    Classes.PRETRE: [
        ("Soins", 75), ("Prier", 80), ("Esquive", 45),
        ("Masse", 55), ("Survie", 40),
    ],
    Classes.MAGE: [
        ("Bâton", 55), ("Esquive", 40), ("Sortilèges", 70),
        ("Pistage", 35), ("Survie", 30),
    ],
    Classes.CHAMAN: [
        ("Chants", 75), ("Esquive", 50), ("Pistage", 55),
        ("Survie", 60), ("Javelot", 60),
    ],
    Classes.MARCHAND: [
        ("Négociation", 80), ("Fanfaronnerie", 60), ("Esquive", 45),
        ("Dague", 50), ("Pistage", 30),
    ],
    Classes.ARTISAN: [
        ("Forger", 70), ("Esquive", 50), ("Marteau", 65),
        ("Equitation", 35), ("Survie", 30),
    ],
}


# ============================================================================
# ÉLÉMENTS DE JEU
# ============================================================================

@dataclass
class Arme:
    """Une arme avec ses caractéristiques RuneQuest."""
    nom: str
    degats: str  # ex: "1D8+1"
    main: str = "1"  # "1" ou "2"
    toucher: int = 0  # modificateur au jet d'attaque

    def degats_aleatoires(self) -> int:
        """Lance les dés de dégâts."""
        total = 0
        parties = self.degats.replace(" ", "").split("+")
        for partie in parties:
            if "D" in partie:
                nombre, faces = partie.split("D")
                total += sum(random.randint(1, int(faces)) for _ in range(int(nombre)))
            elif partie:
                total += int(partie)
        return total


@dataclass
class Equipement:
    """Un objet : arme, armure, gant ou consommable (potion/cristal)."""
    nom: str
    type: str  # "arme", "armure", "gant", "conso"
    degats: str = ""      # pour les armes : ex "1D8+1"
    protection: int = 0   # pour les armures/gants : protection ajoutée
    bonus_comp: int = 0   # bonus de compétence pour les armes
    bonus_esquive: int = 0  # bonus d'Esquive pour armures/gants
    effet: str = ""       # pour conso : "pv" ou "mp"
    valeur: int = 0       # pour conso : PV ou MP régénérés

    def en_arme(self) -> "Arme":
        return Arme(nom=self.nom, degats=self.degats or "1D4",
                    toucher=self.bonus_comp)


# Équipements trouvables dans les coffres de donjon
ARMES_TREASURE = [
    Equipement("Epée large", "arme", "1D10", bonus_comp=5),
    Equipement("Hache de guerre", "arme", "1D10+1"),
    Equipement("Dague empoisonnée", "arme", "1D4+3", bonus_comp=10),
    Equipement("Masse du tonnerre", "arme", "1D12"),
    Equipement("Arc long", "arme", "1D8+2"),
    Equipement("Lance de dragon", "arme", "1D10+2", bonus_comp=5),
]

ARMURES_TREASURE = [
    Equipement("Cotte de mailles", "armure", protection=4),
    Equipement("Armure de plates", "armure", protection=6),
    Equipement("Bouclier massif", "armure", protection=3),
    Equipement("Cape d'ombres", "armure", protection=2, bonus_esquive=10),
    Equipement("Armure draconique", "armure", protection=8),
]

GANTS_TREASURE = [
    Equipement("Gants de fer", "gant", bonus_esquive=10),
    Equipement("Gants d'ombres", "gant", bonus_esquive=15),
    Equipement("Gants de dragon", "gant", protection=2, bonus_esquive=20),
]

CONSOMABLES = [
    Equipement("Potion de soins", "conso", effet="pv", valeur=6),
    Equipement("Grande potion de soins", "conso", effet="pv", valeur=12),
    Equipement("Cristal de mana", "conso", effet="mp", valeur=3),
    Equipement("Elixir de mana", "conso", effet="mp", valeur=6),
]


def butin_monstre(niveau: int) -> Optional[Equipement]:
    """Butin lâché par un monstre vaincu : consommable (PV/MP) ou équipement.
    Retourne None si pas de butin."""
    roll = random.random()
    if roll < 0.45:
        return random.choice(CONSOMABLES)
    if roll < 0.60:
        table = random.choice([ARMES_TREASURE, ARMURES_TREASURE, GANTS_TREASURE])
        return random.choice(table)
    return None


@dataclass
class Sortilege:
    """Un sortilège RuneQuest."""
    nom: str
    cout_pow: int
    degats: Optional[str] = None  # ex: "1D6" ou None pour sorts utilitaires
    portee: str = "Contact"

    def lance(self) -> tuple[bool, int]:
        """Lance le sort. Retourne (succès, dégâts ou 0)."""
        if self.degats:
            return True, Arme(nom=self.nom, degats=self.degats).degats_aleatoires()
        return True, 0


@dataclass
class Personnage:
    """Un personnage RuneQuest."""
    nom: str
    classe: str
    age: int = 25
    genre: str = "M"
    # Caractéristiques (3D6 + modificateurs de classe)
    FOR: int = 10
    CON: int = 10
    SIZ: int = 10
    DEX: int = 10
    INT: int = 10
    POW: int = 10
    CHA: int = 10
    # Valeurs dérivées
    PV: int = 10
    PV_max: int = 10
    MP: int = 10  # Points de magie
    MP_max: int = 10
    # Compétences : dict nom -> valeur %
    competences: Dict[str, int] = field(default_factory=dict)
    # Équipement
    armes: List[Arme] = field(default_factory=list)
    armure: int = 0  # Points de protection
    sortileges: List[Sortilege] = field(default_factory=list)
    # État
    au_sol: bool = False
    defend: bool = False  # +20 Esquive jusqu'au prochain tour
    # Progression
    xp: int = 0
    niveau: int = 1
    ameliorations_en_attente: int = 0
    xp_valeur: int = 50  # XP rapportés quand ce personnage est vaincu
    # Équipement trouvé en donjon
    inventaire: List[Equipement] = field(default_factory=list)
    arme_eq_nom: str = ""    # nom de l'arme équipée (sinon première arme de base)
    armure_eq_nom: str = ""  # nom de l'armure équipée
    gant_eq_nom: str = ""    # nom des gants équipés

    def __post_init__(self):
        if not self.armes:
            self.armes.append(Arme(nom="Epée", degats="1D8+1"))
        if not self.competences:
            self.competences = {"Esquive": 50, "Epée": 50}

    def jet(self, valeur: int, modificateur: int = 0) -> tuple[bool, int]:
        """Lance un D100 contre une valeur cible. Critique si 01 ou 00 avec ≥ valeur."""
        d100 = random.randint(1, 100)
        cible = valeur + modificateur
        reussi = d100 <= cible
        critique = d100 <= 5 or (d100 >= 96 and cible >= 95)
        return reussi or critique, d100

    def prend_degats(self, degats: int) -> bool:
        """Applique des dégâts après armure. Retourne True si mise à terre."""
        # L'armure absorbe la moitié des dégâts (arrondi inf)
        absorption = min(self.protection_totale(), degats // 2)
        restants = degats - absorption
        self.PV -= restants
        if self.PV <= 0:
            self.au_sol = True
            return True
        return False

    def guerir(self, montant: int):
        self.PV = min(self.PV_max, self.PV + montant)
        if self.PV > 0:
            self.au_sol = False

    def recupere_magie(self, montant: int):
        self.MP = min(self.MP_max, self.MP + montant)

    def competance_arme(self, arme: Arme) -> int:
        """Valeur de compétence pour une arme (défaut 50%)."""
        return self.competences.get(arme.nom, 50)

    # ------------------------------------------------------------------
    # ÉQUIPEMENT
    # ------------------------------------------------------------------
    def arme_active(self) -> Arme:
        """Arme équipée : celle choisie, sinon la première arme de base."""
        if self.arme_eq_nom:
            for a in self.armes:
                if a.nom == self.arme_eq_nom:
                    return a
            for eq in self.inventaire:
                if eq.type == "arme" and eq.nom == self.arme_eq_nom:
                    return eq.en_arme()
        return self.armes[0] if self.armes else Arme("Poings", "1D4")

    def protection_totale(self) -> int:
        """Protection de base + bonus de l'armure et des gants équipés."""
        bonus = 0
        for eq in self.inventaire:
            if eq.type in ("armure", "gant") and eq.nom in (self.armure_eq_nom,
                                                            self.gant_eq_nom):
                bonus += eq.protection
        return self.armure + bonus

    def bonus_esquive_total(self) -> int:
        """Bonus d'Esquive des gants et armures équipés."""
        bonus = 0
        for eq in self.inventaire:
            if eq.type in ("armure", "gant") and eq.nom in (self.armure_eq_nom,
                                                            self.gant_eq_nom):
                bonus += eq.bonus_esquive
        return bonus

    def equiper(self, nom_obj: str) -> str:
        """Équipe un objet de l'inventaire (arme, armure ou gant).
        Les consommables se utilisent avec utiliser_conso()."""
        for eq in self.inventaire:
            if eq.nom != nom_obj:
                continue
            if eq.type == "arme":
                self.arme_eq_nom = eq.nom
                if all(a.nom != eq.nom for a in self.armes):
                    self.armes.append(eq.en_arme())
                if eq.nom not in self.competences:
                    self.competences[eq.nom] = 50
                return f"{self.nom} équipe {eq.nom} ({eq.degats})."
            if eq.type == "gant":
                self.gant_eq_nom = eq.nom
                return (f"{self.nom} équipe {eq.nom} "
                        f"(+{eq.bonus_esquive} Esquive).")
            self.armure_eq_nom = eq.nom
            return (f"{self.nom} équipe {eq.nom} "
                    f"(protection totale : {self.protection_totale()}).")
        return f"Objet introuvable : {nom_obj}"

    def utiliser_conso(self, nom_obj: str) -> str:
        """Consomme une potion ou un cristal : régénère PV ou MP."""
        for i, eq in enumerate(self.inventaire):
            if eq.nom != nom_obj or eq.type != "conso":
                continue
            if eq.effet == "pv":
                avant = self.PV
                self.guerir(eq.valeur)
                self.inventaire.pop(i)
                return (f"{self.nom} boit {eq.nom} : +{self.PV - avant} PV "
                        f"({self.PV}/{self.PV_max}).")
            avant_mp = self.MP
            self.recupere_magie(eq.valeur)
            self.inventaire.pop(i)
            return (f"{self.nom} utilise {eq.nom} : +{self.MP - avant_mp} MP "
                    f"({self.MP}/{self.MP_max}).")
        return f"Consommable introuvable : {nom_obj}"

    def ajouter_equipement(self, eq: Equipement):
        """Ajoute un objet trouvé à l'inventaire."""
        self.inventaire.append(eq)

    # ------------------------------------------------------------------
    # AVANCEMENT (règles BRP / RuneQuest)
    # ------------------------------------------------------------------
    def seuil_niveau(self) -> int:
        """XP nécessaires pour le prochain niveau (100 × niveau)."""
        return self.niveau * 100

    def utiliser_competence(self, nom: str, reussi: bool) -> tuple[bool, int, int]:
        """Tente d'améliorer une compétence après un jet réussi.

        Règle BRP : D100 ≤ moitié de la valeur → +1D4.
        Retourne (améliorée, ancienne_valeur, nouvelle_valeur).
        """
        if not reussi or nom not in self.competences:
            return False, 0, 0
        val = self.competences[nom]
        if val >= 100:
            return False, val, val
        if random.randint(1, 100) <= val // 2:
            gain = random.randint(1, 4)
            self.competences[nom] = min(100, val + gain)
            return True, val, self.competences[nom]
        return False, val, val

    def monter_niveau(self):
        """Monte de niveau : les caractéristiques restent inchangées.
        PV/MP restaurés, et une amélioration de compétence (+1D6, choix du joueur)
        est mise en attente."""
        self.niveau += 1
        self.PV = self.PV_max
        self.MP = self.MP_max
        self.au_sol = False
        self.ameliorations_en_attente += 1

    def choisir_amelioration(self, nom: str) -> tuple[bool, int, int]:
        """Dépense une amélioration de niveau : +1D6 sur la compétence choisie
        (plafond 100%). Retourne (ok, ancienne_valeur, nouvelle_valeur)."""
        if self.ameliorations_en_attente <= 0 or nom not in self.competences:
            return False, 0, 0
        val = self.competences[nom]
        gain = random.randint(1, 6)
        self.competences[nom] = min(100, val + gain)
        self.ameliorations_en_attente -= 1
        return True, val, self.competences[nom]

    def gagner_xp(self, montant: int) -> int:
        """Ajoute de l'XP. Retourne le nombre de niveaux gagnés."""
        self.xp += montant
        niveaux = 0
        while self.xp >= self.seuil_niveau():
            self.xp -= self.seuil_niveau()
            self.monter_niveau()
            niveaux += 1
        return niveaux

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Personnage":
        data = dict(data)
        armes = [Arme(**a) for a in data.pop("armes", [])]
        sortileges = [Sortilege(**s) for s in data.pop("sortileges", [])]
        inventaire = [Equipement(**e) for e in data.pop("inventaire", [])]
        p = cls(**data)
        p.armes = armes
        p.sortileges = sortileges
        p.inventaire = inventaire
        return p


# ============================================================================
# CRÉATION DE PERSONNAGE
# ============================================================================

def _jet_carac(mod: int) -> int:
    return sum(random.randint(1, 6) for _ in range(3)) + mod


def creer_personnage(nom: str, classe: str) -> Personnage:
    """Crée un nouveau personnage avec les règles RuneQuest."""
    if classe not in MODIFICATEURS_CLASSE:
        raise ValueError(f"Classe inconnue: {classe}")

    mods = MODIFICATEURS_CLASSE[classe]

    p = Personnage(nom=nom, classe=classe)
    p.FOR = _jet_carac(mods["FOR"])
    p.CON = _jet_carac(mods["CON"])
    p.SIZ = _jet_carac(mods["SIZ"])
    p.DEX = _jet_carac(mods["DEX"])
    p.INT = _jet_carac(mods["INT"])
    p.POW = _jet_carac(mods["POW"])
    p.CHA = _jet_carac(mods["CHA"])

    # Valeurs dérivées RuneQuest
    p.PV_max = max(1, (p.CON + p.SIZ) // 2)
    p.PV = p.PV_max
    p.MP_max = max(0, p.POW // 5)
    p.MP = p.MP_max

    # Compétences de classe
    p.competences = {}
    for nom_comp, val in COMPETENCES_CLASSE[classe]:
        p.competences[nom_comp] = val

    # Équipement de base selon la classe
    if classe == Classes.GUERRIER:
        p.armes = [Arme(nom="Epée", degats="1D8+1"), Arme(nom="Lance", degats="1D6+1", main="2")]
        p.armure = 4
    elif classe == Classes.VOYOU:
        p.armes = [Arme(nom="Dague", degats="1D4+1")]
        p.armure = 2
    elif classe in (Classes.MAGE, Classes.PRETRE, Classes.CHAMAN):
        p.armes = [Arme(nom="Bâton", degats="1D6")]
        p.armure = 0
        p.sortileges = [
            Sortilege(nom="Trait de magie", cout_pow=1, degats="1D6"),
            Sortilege(nom="Soins", cout_pow=2),
        ]
    else:
        p.armes = [Arme(nom="Epée", degats="1D8")]
        p.armure = 2

    return p


# ============================================================================
# BESTIAAIRE
# ============================================================================

# carac = (FOR, CON, SIZ, DEX, INT, POW, CHA) — valeurs fixes pour l'équilibrage
BESTIAIRE = {
    "Gobelin": {
        "classe": Classes.VOYOU, "carac": (12, 10, 10, 14, 10, 10, 10),
        "pv": 8, "armure": 2, "arme": ("Dague", "1D4+1"), "comp": 70, "xp": 40,
    },
    "Loup géant": {
        "classe": Classes.VOYOU, "carac": (14, 12, 12, 16, 8, 10, 6),
        "pv": 10, "armure": 0, "arme": ("Morsures", "1D6+1"), "comp": 75, "xp": 50,
    },
    "Squelette": {
        "classe": Classes.GUERRIER, "carac": (13, 13, 13, 12, 10, 12, 6),
        "pv": 9, "armure": 2, "arme": ("Epée", "1D8"), "comp": 55, "xp": 55,
    },
    "Orc": {
        "classe": Classes.GUERRIER, "carac": (16, 14, 12, 12, 10, 10, 8),
        "pv": 12, "armure": 4, "arme": ("Hache", "1D8"), "comp": 65, "xp": 60,
    },
    "Troll": {
        "classe": Classes.GUERRIER, "carac": (18, 16, 16, 10, 10, 12, 8),
        "pv": 18, "armure": 6, "arme": ("Masse", "1D10+2"), "comp": 60, "xp": 90,
    },
    "Dragonnet": {
        "classe": Classes.MAGE, "carac": (14, 14, 14, 14, 14, 16, 10),
        "pv": 15, "armure": 4, "arme": ("Griffes", "1D8+1"), "comp": 65, "xp": 110,
    },
    "Dragon": {
        "classe": Classes.MAGE, "carac": (18, 18, 18, 16, 16, 18, 12),
        "pv": 30, "armure": 8, "arme": ("Morsures de dragon", "2D6+2"), "comp": 75, "xp": 200,
    },
}

# Progression des monstres dans les donjons selon la profondeur des salles
ZONES_MONSTRES = [
    (0.0, ["Gobelin", "Loup géant"]),          # début du donjon
    (0.4, ["Squelette", "Orc"]),               # milieu
    (0.7, ["Troll", "Dragonnet"]),             # fin
]


def types_monstres_pour_niveau(niveau: int) -> List[str]:
    """Types de monstres autorisés selon le niveau de l'équipe.
    Début : Gobelins et Loups uniquement. Le Dragon n'apparaît qu'au niveau 7+."""
    if niveau >= 7:
        return ["Gobelin", "Loup géant", "Squelette", "Orc", "Troll",
                "Dragonnet", "Dragon"]
    if niveau >= 5:
        return ["Gobelin", "Loup géant", "Squelette", "Orc", "Troll", "Dragonnet"]
    if niveau >= 3:
        return ["Gobelin", "Loup géant", "Squelette", "Orc"]
    return ["Gobelin", "Loup géant"]


def creer_monstre(type_nom: str, niveau_hero: int = 1) -> Personnage:
    """Crée un monstre du bestiaire, adapté au niveau de l'équipe.

    Plus l'équipe est haut niveau, plus les monstres ont de PV, de
    compétences, de protection, de dégâts et rapportent d'XP."""
    cfg = BESTIAIRE[type_nom]
    bonus = max(0, niveau_hero - 1)
    p = Personnage(nom=type_nom, classe=cfg["classe"])
    p.FOR, p.CON, p.SIZ, p.DEX, p.INT, p.POW, p.CHA = cfg["carac"]
    p.PV_max = p.PV = cfg["pv"] + 2 * bonus
    p.MP_max = p.MP = max(0, p.POW // 5) + bonus // 2
    p.armure = cfg["armure"] + bonus // 2
    nom_arme, degats = cfg["arme"]
    if bonus >= 2:
        degats = f"{degats}+{bonus // 2}"  # dégâts accrus avec le niveau
    p.armes = [Arme(nom=nom_arme, degats=degats)]
    comp = cfg["comp"] + 2 * bonus
    p.competences = {nom_arme: comp, "Esquive": max(40, comp - 10)}
    p.xp_valeur = int(cfg["xp"] * (1 + 0.25 * bonus))
    if cfg["classe"] in (Classes.MAGE, Classes.PRETRE, Classes.CHAMAN):
        p.sortileges = [Sortilege(nom="Trait de feu", cout_pow=1,
                                  degats=f"1D6+{2 + bonus // 2}")]
    return p


# ============================================================================
# DONJONS
# ============================================================================

TYPE_COMBAT = "combat"
TYPE_TREASURE = "trésor"
TYPE_PIEGE = "piège"
TYPE_BOSS = "boss"


@dataclass
class Salle:
    """Une salle de donjon."""
    type: str
    description: str
    monstres: List[Personnage] = field(default_factory=list)


class Donjon:
    """Un donjon : succession de salles (combats, trésors, pièges) avec un boss final."""

    def __init__(self, niveau_hero: int, profondeur: int = 5):
        self.profondeur = profondeur
        self.salles: List[Salle] = []
        self.index = 0
        self._generer(niveau_hero)

    def _generer(self, niveau: int):
        n = self.profondeur
        autorises = types_monstres_pour_niveau(niveau)
        for i in range(n - 1):
            roll = random.random()
            ratio = i / max(1, n - 1)
            if roll < 0.6:
                # Les monstres s'adaptent à la profondeur DU DONJON,
                # bornés par le niveau de l'équipe
                zone = ZONES_MONSTRES[0][1]
                for seuil, types in ZONES_MONSTRES:
                    if ratio >= seuil:
                        zone = types
                zone = [t for t in zone if t in autorises] or autorises
                nb = random.randint(1, min(3, 1 + niveau // 2))
                monos = [creer_monstre(random.choice(zone), niveau)
                         for _ in range(nb)]
                noms = ", ".join(m.nom for m in monos)
                self.salles.append(Salle(TYPE_COMBAT, f"Rencontre : {noms}!", monos))
            elif roll < 0.8:
                self.salles.append(Salle(TYPE_TREASURE, "Un coffre au trésor !", []))
            else:
                self.salles.append(Salle(TYPE_PIEGE, "Un piège sur le passage !", []))
        # Boss final adapté au niveau de l'équipe (même progression)
        if niveau >= 7:
            boss = "Dragon"
        elif niveau >= 5:
            boss = random.choice(["Troll", "Dragonnet"])
        elif niveau >= 3:
            boss = "Orc"
        else:
            boss = "Loup géant"
        self.salles.append(Salle(TYPE_BOSS, f"{boss} vous attend au fond du donjon!",
                                 [creer_monstre(boss, niveau)]))

    def salle_courante(self) -> Optional[Salle]:
        if self.index < len(self.salles):
            return self.salles[self.index]
        return None

    def avancer(self):
        self.index += 1

    def termine(self) -> bool:
        return self.index >= len(self.salles)


def ouvrir_coffre(hero: Personnage) -> str:
    """Ouvre un coffre au trésor : équipement, consommable, XP, soins ou magie."""
    roll = random.random()
    if roll < 0.25:
        # Arme ou armure à équiper depuis la fiche du personnage
        table = random.choice([ARMES_TREASURE, ARMURES_TREASURE])
        eq = random.choice(table)
        hero.ajouter_equipement(eq)
        detail = (f"({eq.degats})" if eq.type == "arme"
                  else f"(+{eq.protection} protection)")
        return (f"Coffre : vous trouvez {eq.nom} {detail}! "
                f"Équipez-le depuis la fiche de {hero.nom}.")
    elif roll < 0.40:
        # Gant (bonus Esquive) ou consommable PV/MP
        if random.random() < 0.5:
            eq = random.choice(GANTS_TREASURE)
            hero.ajouter_equipement(eq)
            return (f"Coffre : vous trouvez {eq.nom} "
                    f"(+{eq.bonus_esquive} Esquive)! Équipez-le depuis la fiche.")
        eq = random.choice(CONSOMABLES)
        hero.ajouter_equipement(eq)
        return (f"Coffre : vous trouvez {eq.nom} "
                f"({eq.effet.upper()} +{eq.valeur})! Utilisez-le depuis la fiche.")
    elif roll < 0.65:
        gain = random.randint(25, 75)
        niveaux = hero.gagner_xp(gain)
        msg = f"Coffre : {gain} XP trouvés! ({hero.xp}/{hero.seuil_niveau()})"
        if niveaux:
            msg += f" ★ NIVEAU {hero.niveau}! Choisissez une compétence à améliorer. ★"
        return msg
    elif roll < 0.85:
        hero.guerir(hero.PV_max)
        return "Coffre : potion de soins! PV restaurés au maximum."
    else:
        hero.recupere_magie(hero.MP_max)
        return "Coffre : élixir de magie! Points de magie restaurés."


def defuser_piege(hero: Personnage) -> str:
    """Tente de désamorcer un piège avec un jet d'Esquive. Échec = 1D6 dégâts."""
    comp = hero.competences.get("Esquive", 25)
    reussi, d100 = hero.jet(comp)
    if reussi:
        amp, av, ap = hero.utiliser_competence("Esquive", True)
        msg = f"Piège esquivé de justesse (D100={d100})!"
        if amp:
            msg += f" Esquive progresse : {av}% → {ap}%."
        return msg
    degats = random.randint(1, 6)
    hero.prend_degats(degats)
    return f"Piège activé! (D100={d100}) {degats} dégâts! PV: {hero.PV}"


# ============================================================================
# SYSTÈME DE COMBAT AU TOUR PAR TOUR
# ============================================================================

class Combat:
    """Gère un combat au tour par tour avec initiative DEX."""

    def __init__(self, heroes: List[Personnage], ennemis: List[Personnage]):
        self.heroes = heroes
        self.ennemis = ennemis
        self.tour = 0
        self.xp_par_ennemi = 50

    def _vivants(self, liste: List[Personnage]) -> List[Personnage]:
        return [p for p in liste if p.PV > 0]

    def actions_disponibles(self, hero: Personnage) -> List[Dict[str, Any]]:
        """Liste les actions que le héros peut choisir à ce tour.

        cible_type : "ennemi" (attaques, sorts offensifs), "allié" (soins), None.
        """
        actions: List[Dict[str, Any]] = []
        for arme in hero.armes:
            actions.append({
                "type": "attaque", "arme": arme, "cible_type": "ennemi",
                "label": f"Attaquer : {arme.nom} ({arme.degats}) — comp {hero.competance_arme(arme)}%",
                "disponible": True,
            })
        for sort in hero.sortileges:
            dispo = hero.MP >= sort.cout_pow
            label = f"Sort : {sort.nom} (MP {sort.cout_pow})"
            if not dispo:
                label += " — MP insuffisant"
            actions.append({
                "type": "sort", "sort": sort,
                "cible_type": "allié" if sort.degats is None else "ennemi",
                "label": label, "disponible": dispo,
            })
        actions.append({
            "type": "defendre", "cible_type": None,
            "label": "Défendre (+20 Esquive jusqu'au prochain tour)",
            "disponible": True,
        })
        return actions

    def ennemis_vivants(self) -> List[Personnage]:
        return self._vivants(self.ennemis)

    def heroes_vivants(self) -> List[Personnage]:
        return self._vivants(self.heroes)

    def jouer_action_hero(self, hero: Personnage, action: Dict[str, Any],
                          cible: Optional[Personnage] = None) -> List[str]:
        """Résout l'action choisie par le héros. Retourne les messages."""
        self.tour += 1
        messages = [f"\n=== {hero.nom} ==="]
        t = action["type"]
        if t == "attaque":
            messages.append(self.attaquer(hero, cible, action["arme"]))
        elif t == "sort":
            messages.append(self.lancer_sort(hero, cible, action["sort"]))
        elif t == "defendre":
            hero.defend = True
            messages.append(f"{hero.nom} se défend (+20 Esquive).")
        return messages

    def tour_ennemis(self) -> List[str]:
        """Les ennemis agissent automatiquement (ordre DEX, cible aléatoire)."""
        messages = []
        for ennemi in sorted(self._vivants(self.ennemis),
                             key=lambda e: e.DEX, reverse=True):
            cibles = self._vivants(self.heroes)
            if not cibles:
                break
            cible = random.choice(cibles)
            sorts_offensifs = [s for s in ennemi.sortileges if s.degats]
            if sorts_offensifs and ennemi.MP >= sorts_offensifs[0].cout_pow:
                messages.append(self.lancer_sort(ennemi, cible, sorts_offensifs[0]))
            else:
                messages.append(self.attaquer(ennemi, cible))
        return messages

    def fin_manche(self):
        """En fin de round : le bonus de défense s'efface."""
        for h in self.heroes:
            h.defend = False

    def _distribution_xp(self, attaquant: Personnage, victime: Personnage) -> str:
        """Accorde l'XP au héros qui a tué un ennemi, avec butin possible."""
        if attaquant not in self.heroes:
            return ""
        gain = victime.xp_valeur
        niveaux = attaquant.gagner_xp(gain)
        msg = (f" {attaquant.nom} gagne {gain} XP "
               f"({attaquant.xp}/{attaquant.seuil_niveau()}).")
        butin = butin_monstre(victime.niveau)
        if butin:
            attaquant.ajouter_equipement(butin)
            if butin.type == "conso":
                msg += f" Butin : {butin.nom} ({butin.effet.upper()} +{butin.valeur})."
            else:
                msg += f" Butin : {butin.nom} à équiper !"
        if niveaux:
            msg += (f" ★ {attaquant.nom} PASSE AU NIVEAU {attaquant.niveau}! ★"
                    f" Choisissez une compétence à améliorer (+1D6).")
        return msg

    def attaquer(self, attaquant: Personnage, defenseur: Personnage,
                 arme: Optional[Arme] = None) -> str:
        """Résout une attaque au corps à corps avec esquive et avancement."""
        if arme is None:
            arme = attaquant.arme_active()
        if arme.nom not in attaquant.competences:
            attaquant.competences[arme.nom] = 50
        comp = attaquant.competance_arme(arme)
        reussi, d100 = attaquant.jet(comp, arme.toucher)

        if not reussi:
            return f"{attaquant.nom} rate son attaque à l'{arme.nom} (D100={d100}, cible={comp})"

        # Avancement BRP : la compétence d'arme peut progresser
        ameliore, avant, apres = attaquant.utiliser_competence(arme.nom, True)
        note = f" ({arme.nom} progresse : {avant}% → {apres}%)" if ameliore else ""

        # Le défenseur peut esquiver (+20 s'il était en position défensive,
        # + bonus des gants/armures équipés)
        comp_esquive = defenseur.competences.get("Esquive", 25)
        bonus_def = 20 if defenseur.defend else 0
        bonus_eq = defenseur.bonus_esquive_total()
        esquive, d100_def = defenseur.jet(
            comp_esquive, defenseur.DEX - 10 + bonus_def + bonus_eq)
        if esquive:
            amp, av, ap = defenseur.utiliser_competence("Esquive", True)
            note_e = f" — Esquive de {defenseur.nom} progresse : {av}% → {ap}%" if amp else ""
            return (f"{attaquant.nom} touche {defenseur.nom} mais esquive! "
                    f"(attaque D100={d100}, esquive D100={d100_def}/{comp_esquive}){note_e}")

        degats = arme.degats_aleatoires()
        vivant = defenseur.PV > 0
        au_sol = defenseur.prend_degats(degats)
        msg = f"{attaquant.nom} blesse {defenseur.nom} avec {arme.nom}: {degats} dégâts (PV: {defenseur.PV})"
        if au_sol:
            msg += f" — {defenseur.nom} EST À TERRE!"
        if vivant and defenseur.PV <= 0:
            msg += self._distribution_xp(attaquant, defenseur)
        return msg + note

    def lancer_sort(self, lanceur: Personnage, cible: Personnage, sort: Sortilege) -> str:
        """Lance un sortilège aux dépens de points de magie."""
        if lanceur.MP < sort.cout_pow:
            return f"{lanceur.nom} n'a pas assez de MP pour {sort.nom}"

        # Jet de POW contre difficulté du sort (base 50 + modificateur)
        reussi, d100 = lanceur.jet(50 + lanceur.INT - 10)
        if not reussi:
            lanceur.MP -= sort.cout_pow // 2  # Échec à mi-côt
            return f"{lanceur.nom} rate {sort.nom} (D100={d100})! MP perdu: {sort.cout_pow // 2}"

        lanceur.MP -= sort.cout_pow
        succes, degats = sort.lance()
        if degats > 0:
            vivant = cible.PV > 0
            au_sol = cible.prend_degats(degats)
            msg = f"{lanceur.nom} lance {sort.nom} sur {cible.nom}: {degats} dégâts (PV: {cible.PV})"
            if au_sol:
                msg += f" — {cible.nom} EST À TERRE!"
            if vivant and cible.PV <= 0:
                msg += self._distribution_xp(lanceur, cible)
            return msg
        else:
            cible.guerir(2 * lanceur.INT // 10 + 1)
            return f"{lanceur.nom} lance {sort.nom} sur {cible.nom}: soins! (PV: {cible.PV})"

    def est_fini(self) -> bool:
        return not self._vivants(self.heroes) or not self._vivants(self.ennemis)

    def resultat(self) -> str:
        if self._vivants(self.heroes):
            return "Victoire des héros!"
        return "Défaite des héros..."


# ============================================================================
# SAUVEGARDE / CHARGEMENT
# ============================================================================

def sauvegarder(partie: Dict[str, Any], filename: str = "sauvegarde_rpg.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(partie, f, ensure_ascii=False, indent=2)
    print(f"Partie sauvegardée dans {filename}")


def charger(filename: str = "sauvegarde_rpg.json") -> Optional[Dict[str, Any]]:
    if not os.path.exists(filename):
        print(f"Aucune sauvegarde: {filename}")
        return None
    with open(filename, "r", encoding="utf-8") as f:
        return json.load(f)


# ============================================================================
# INTERFACE TEXTE
# ============================================================================

def afficher_personnage(p: Personnage):
    print(f"\n{'='*50}")
    print(f"  {p.nom} — {p.classe} ({p.genre}, {p.age} ans) — Niveau {p.niveau}")
    print(f"{'='*50}")
    print(f"FOR:{p.FOR}  CON:{p.CON}  SIZ:{p.SIZ}  DEX:{p.DEX}")
    print(f"INT:{p.INT}  POW:{p.POW}  CHA:{p.CHA}")
    print(f"PV: {p.PV}/{p.PV_max}   MP: {p.MP}/{p.MP_max}   Protection: {p.protection_totale()}"
          f"   Esquive bonus: +{p.bonus_esquive_total()}")
    print(f"XP: {p.xp}/{p.seuil_niveau()} (prochain niveau)")
    print(f"Arme équipée : {p.arme_active().nom} ({p.arme_active().degats})")
    if p.armure_eq_nom:
        print(f"Armure équipée : {p.armure_eq_nom}")
    if p.gant_eq_nom:
        print(f"Gants équipés : {p.gant_eq_nom}")
    print("\nCompétences:")
    for nom, val in sorted(p.competences.items()):
        print(f"  {nom}: {val}%")
    print("\nArmes:")
    for arme in p.armes:
        print(f"  {arme.nom} ({arme.degats}) — comp: {p.competance_arme(arme)}%")
    if p.sortileges:
        print("\nSortilèges:")
        for s in p.sortileges:
            print(f"  {s.nom} (MP: {s.cout_pow})")
    if p.inventaire:
        print("\nInventaire (équipement et consommables) :")
        for eq in p.inventaire:
            if eq.type == "arme":
                detail = eq.degats
            elif eq.type == "conso":
                detail = f"{eq.effet.upper()} +{eq.valeur}"
            elif eq.type == "gant":
                detail = f"+{eq.bonus_esquive} Esquive"
            else:
                detail = f"+{eq.protection} protection"
            marque = " [ÉQUIPÉ]" if eq.nom in (p.arme_eq_nom, p.armure_eq_nom,
                                               p.gant_eq_nom) else ""
            print(f"  {eq.nom} ({eq.type}, {detail}){marque}")
    print()


def menu_equipe() -> List[Personnage]:
    """Crée une équipe de 3 personnages choisis par le joueur."""
    print("\n--- Création de votre équipe (3 personnages) ---")
    classes = list(MODIFICATEURS_CLASSE.keys())
    equipe: List[Personnage] = []
    for i in range(1, 4):
        print(f"\n--- Membre {i}/3 ---")
        nom = input("Nom: ") or f"Aventurier{i}"
        print("Classes : " + ", ".join(f"{j + 1}.{c}" for j, c in enumerate(classes)))
        choix = input("Classe (numéro): ")
        try:
            classe = classes[int(choix) - 1]
        except (ValueError, IndexError):
            classe = Classes.GUERRIER
        membre = creer_personnage(nom, classe)
        equipe.append(membre)
        afficher_personnage(membre)
    return equipe


def _choisir_cible(liste: List[Personnage], type_: str) -> Personnage:
    if len(liste) == 1:
        return liste[0]
    print(f"Cibles ({type_}) :")
    for i, p in enumerate(liste, 1):
        print(f"  {i}. {p.nom} ({p.PV} PV)")
    choix = input("Cible (numéro): ")
    try:
        return liste[int(choix) - 1]
    except (ValueError, IndexError):
        return liste[0]


def combat_interactif(heroes: List[Personnage], ennemis: List[Personnage]):
    combat = Combat(heroes, ennemis)
    print("\n" + "!"*50)
    print("  COMBAT!")
    print("!"*50)

    while not combat.est_fini():
        print("\n--- Équipe ---")
        for h in heroes:
            etat = " [À TERRE]" if h.PV <= 0 else ""
            print(f"  {h.nom} ({h.classe}) : {h.PV}/{h.PV_max} PV  MP {h.MP}/{h.MP_max}{etat}")
        print("--- Ennemis ---")
        for e in ennemis:
            etat = " [À TERRE]" if e.PV <= 0 else ""
            print(f"  {e.nom}: {e.PV}/{e.PV_max} PV{etat}")

        # Chaque héros vivant choisit son action à tour de rôle
        for hero in combat.heroes_vivants():
            if combat.est_fini():
                break
            print(f"\n--- {hero.nom} agit ---")
            actions = combat.actions_disponibles(hero)
            for i, a in enumerate(actions, 1):
                print(f"  {i}. {a['label']}")
            choix = input("Action (numéro): ")
            try:
                action = actions[int(choix) - 1]
            except (ValueError, IndexError):
                print("Choix invalide.")
                continue
            if not action["disponible"]:
                print("Action impossible (ressources insuffisantes).")
                continue

            cible = None
            ct = action.get("cible_type")
            if ct == "ennemi":
                cible = _choisir_cible(combat.ennemis_vivants(), "ennemi")
            elif ct == "allié":
                cible = _choisir_cible(combat.heroes_vivants(), "allié")

            for msg in combat.jouer_action_hero(hero, action, cible):
                print(msg)

        if combat.est_fini():
            break

        # Les ennemis ripostent
        for msg in combat.tour_ennemis():
            print(msg)
        combat.fin_manche()

        if not combat.est_fini():
            input("\nEntrée pour le round suivant...")

    print("\n" + "="*50)
    print(f"  {combat.resultat()}")
    print("="*50)


def choisir_ameliorations_interactif(hero: Personnage):
    """Fait choisir au joueur les compétences à améliorer (niveau up en attente)."""
    while hero.ameliorations_en_attente > 0:
        print(f"\n★ {hero.nom} NIVEAU {hero.niveau} ! Choisissez une compétence à améliorer (+1D6) ★")
        comps = sorted(hero.competences.items())
        for i, (nom_c, val_c) in enumerate(comps, 1):
            print(f"  {i}. {nom_c} : {val_c}%")
        choix = input("Compétence (numéro): ")
        try:
            nom_choisi = comps[int(choix) - 1][0]
        except (ValueError, IndexError):
            nom_choisi = comps[0][0]
        ok, avant, apres = hero.choisir_amelioration(nom_choisi)
        if ok:
            print(f"{nom_choisi} : {avant}% → {apres}%")


def gerer_equipement_interactif(equipe: List[Personnage]):
    """Permet d'équiper les objets et de consommer les potions/cristaux."""
    for h in equipe:
        if not h.inventaire:
            continue
        print(f"\n--- Inventaire de {h.nom} ---")
        for i, eq in enumerate(h.inventaire, 1):
            if eq.type == "arme":
                detail = eq.degats
            elif eq.type == "conso":
                detail = f"{eq.effet.upper()} +{eq.valeur}"
            elif eq.type == "gant":
                detail = f"+{eq.bonus_esquive} Esquive"
            else:
                detail = f"+{eq.protection} protection"
            marque = " [ÉQUIPÉ]" if eq.nom in (h.arme_eq_nom, h.armure_eq_nom,
                                               h.gant_eq_nom) else ""
            print(f"  {i}. {eq.nom} ({eq.type}, {detail}){marque}")
        choix = input(f"Objet pour {h.nom} (numéro, Entrée pour passer): ")
        if not choix.strip():
            continue
        try:
            eq = h.inventaire[int(choix) - 1]
        except (ValueError, IndexError):
            print("Choix invalide.")
            continue
        if eq.type == "conso":
            print(h.utiliser_conso(eq.nom))
        else:
            print(h.equiper(eq.nom))


def _premier_vivant(equipe: List[Personnage]) -> Optional[Personnage]:
    vivants = [h for h in equipe if h.PV > 0]
    return vivants[0] if vivants else None


def explorer_donjon(equipe: List[Personnage]):
    """Parcourt un donjon salle par salle avec toute l'équipe."""
    donjon = Donjon(max(h.niveau for h in equipe))
    print(f"\n🗝 Vous entrez dans un donjon de {len(donjon.salles)} salles!")
    while not donjon.termine():
        salle = donjon.salle_courante()
        print(f"\n{'='*50}\n  SALLE {donjon.index + 1}/{len(donjon.salles)} — {salle.description}\n{'='*50}")
        if salle.type in (TYPE_COMBAT, TYPE_BOSS):
            combat_interactif(equipe, salle.monstres)
        else:
            meneur = _premier_vivant(equipe)
            if meneur is None:
                break
            if salle.type == TYPE_TREASURE:
                print(ouvrir_coffre(menteur))
            elif salle.type == TYPE_PIEGE:
                print(defuser_piege(menteur))
        if _premier_vivant(equipe) is None:
            print("\nVotre équipe est à terre... Les ténèbres du donjon vous engloutissent. FIN.")
            return
        for h in equipe:
            choisir_ameliorations_interactif(h)
        gerer_equipement_interactif(equipe)
        donjon.avancer()
        if not donjon.termine():
            input("Entrée pour la salle suivante...")
    print("\n🎉 DONJON TERMINÉ! Vous en ressortez vivants et plus forts!")


def main():
    print("Bienvenue dans le RPG RuneQuest!")

    while True:
        print("\n1. Nouvelle équipe")
        print("2. Charger une partie")
        print("3. Quitter")
        choix = input("Choix: ")

        if choix == "1":
            equipe = menu_equipe()

            print("\n1. Combat rapide (bestiaire aléatoire)")
            print("2. Explorer un donjon")
            mode = input("Choix: ")

            if mode == "2":
                explorer_donjon(equipe)
            else:
                monos = [creer_monstre(random.choice(list(BESTIAIRE.keys())))
                         for _ in range(2)]
                print(f"\nDes monstres surgissent: {', '.join(m.nom for m in monos)}!")
                combat_interactif(equipe, monos)

            for h in equipe:
                choisir_ameliorations_interactif(h)
            gerer_equipement_interactif(equipe)

            if input("\nSauvegarder? (o/n): ").lower() == "o":
                sauvegarder({"equipe": [h.to_dict() for h in equipe]})

        elif choix == "2":
            data = charger()
            if data and "equipe" in data:
                equipe = [Personnage.from_dict(d) for d in data["equipe"]]
                for h in equipe:
                    afficher_personnage(h)
            input("\nEntrée pour continuer...")

        elif choix == "3":
            print("Au revoir, aventuriers!")
            break
        else:
            print("Choix invalide.")


if __name__ == "__main__":
    main()
