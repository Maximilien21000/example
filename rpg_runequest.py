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
        ("Lance", 80), ("Epée", 75), ("Esquive", 60),
        ("Equitation", 40), ("Survie", 25), ("Tir à l'arc", 60),
    ],
    Classes.VOYOU: [
        ("Dague", 85), ("Esquive", 70), ("Fanfaronnerie", 55),
        ("Pistage", 50), ("Vol", 40), ("Salto arrière", 65),
    ],
    Classes.PRETRE: [
        ("Soins", 75), ("Prier", 80), ("Esquive", 45),
        ("Masse", 70), ("Survie", 40),
    ],
    Classes.MAGE: [
        ("Bâton", 70), ("Esquive", 40), ("Sortilèges", 70),
        ("Pistage", 35), ("Survie", 30),
    ],
    Classes.CHAMAN: [
        ("Chants", 75), ("Esquive", 50), ("Pistage", 55),
        ("Survie", 60), ("Javelot", 75),
    ],
    Classes.MARCHAND: [
        ("Négociation", 80), ("Fanfaronnerie", 60), ("Esquive", 45),
        ("Dague", 65), ("Pistage", 30),
    ],
    Classes.ARTISAN: [
        ("Forger", 70), ("Esquive", 50), ("Marteau", 80),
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
    """Un objet : arme, armure, gant ou consommable (potion/cristal).

    Restrictions RuneQuest :
    - classes : classes autorisées à équiper (vide = toutes les classes)
    - force_min : FOR minimum requis pour utiliser l'objet
    """
    nom: str
    type: str  # "arme", "armure", "gant", "conso"
    degats: str = ""      # pour les armes : ex "1D8+1"
    protection: int = 0   # pour les armures/gants : protection ajoutée
    bonus_comp: int = 0   # bonus de compétence pour les armes
    bonus_esquive: int = 0  # bonus d'Esquive pour armures/gants
    effet: str = ""       # pour conso : "pv" ou "mp"
    valeur: int = 0       # pour conso : PV ou MP régénérés
    classes: List[str] = field(default_factory=list)  # restrictions de classe
    force_min: int = 0    # FOR minimum requis

    def en_arme(self) -> "Arme":
        return Arme(nom=self.nom, degats=self.degats or "1D4",
                    toucher=self.bonus_comp)

    def restrictions_texte(self) -> str:
        """Description des restrictions d'usage pour l'affichage."""
        parts = []
        if self.classes:
            parts.append("/".join(self.classes))
        if self.force_min:
            parts.append(f"FOR {self.force_min}+")
        return f" [{', '.join(parts)}]" if parts else ""


# Équipements trouvables dans les coffres de donjon et les butins.
# Restrictions de classe et de force selon l'esprit de RuneQuest.
G = Classes.GUERRIER
V = Classes.VOYOU
P = Classes.PRETRE
M = Classes.MAGE
C = Classes.CHAMAN
A = Classes.ARTISAN

ARMES_TREASURE = [
    Equipement("Epée large", "arme", "1D10", bonus_comp=5, force_min=10),
    Equipement("Hache de guerre", "arme", "1D10+1", force_min=12,
               classes=[G, A]),
    Equipement("Dague empoisonnée", "arme", "1D4+3", bonus_comp=10),
    Equipement("Masse du tonnerre", "arme", "1D12", force_min=14,
               classes=[G, A]),
    Equipement("Arc long", "arme", "1D8+2", classes=[V, C]),
    Equipement("Lance de dragon", "arme", "1D10+2", bonus_comp=5,
               force_min=12, classes=[G, C]),
]

ARMURES_TREASURE = [
    Equipement("Cotte de mailles", "armure", protection=4),
    Equipement("Armure de plates", "armure", protection=6, classes=[G, A]),
    Equipement("Bouclier massif", "armure", protection=3, classes=[G]),
    Equipement("Cape d'ombres", "armure", protection=2, bonus_esquive=10,
               classes=[V, M, C]),
    Equipement("Armure draconique", "armure", protection=8, classes=[G, P]),
]

GANTS_TREASURE = [
    Equipement("Gants de fer", "gant", bonus_esquive=10, classes=[G, A]),
    Equipement("Gants d'ombres", "gant", bonus_esquive=15, classes=[V, M]),
    Equipement("Gants de dragon", "gant", protection=2, bonus_esquive=20,
               classes=[G, C]),
]

CONSOMABLES = [
    Equipement("Potion de soins", "conso", effet="pv", valeur=6),
    Equipement("Grande potion de soins", "conso", effet="pv", valeur=12),
    # Les cristaux AUGMENTENT le nombre maximum de points de mana (MP max),
    # contrairement aux potions qui régénèrent les PV actuels.
    Equipement("Cristal de mana", "conso", effet="mp_max", valeur=3),
    Equipement("Elixir de mana", "conso", effet="mp_max", valeur=6),
]


def label_effet(eq: Equipement) -> str:
    """Label lisible de l'effet d'un consommable."""
    return {"pv": "PV", "mp": "MP", "mp_max": "MP max"}.get(eq.effet, eq.effet)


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
    defend: bool = False  # +10 Esquive jusqu'au prochain tour
    # Progression
    xp: int = 0
    niveau: int = 1
    ameliorations_en_attente: int = 0
    xp_valeur: int = 50  # XP rapportés quand ce personnage est vaincu
    # Équipement équipé (objets Equipement, l'inventaire est commun à l'équipe)
    arme_eq: Optional[Equipement] = None
    armure_eq: Optional[Equipement] = None
    gant_eq: Optional[Equipement] = None

    def __post_init__(self):
        if not self.armes:
            self.armes.append(Arme(nom="Epée", degats="1D8+1"))
        if not self.competences:
            self.competences = {"Esquive": 50, "Epée": 50}

    def jet(self, valeur: int, modificateur: int = 0) -> tuple[bool, int]:
        """Lance un D100 contre une valeur cible. Réussi si D100 ≤ cible."""
        d100 = random.randint(1, 100)
        cible = valeur + modificateur
        reussi = d100 <= cible
        return reussi, d100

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
    # ÉQUIPEMENT (l'inventaire est commun à l'équipe : voir classe Equipe)
    # ------------------------------------------------------------------
    def arme_active(self) -> Arme:
        """Arme équipée : celle choisie, sinon la première arme de base."""
        if self.arme_eq is not None:
            return self.arme_eq.en_arme()
        return self.armes[0] if self.armes else Arme("Poings", "1D4")

    def protection_totale(self) -> int:
        """Protection de base + bonus de l'armure et des gants équipés."""
        bonus = 0
        for eq in (self.armure_eq, self.gant_eq):
            if eq is not None:
                bonus += eq.protection
        return self.armure + bonus

    def bonus_esquive_total(self) -> int:
        """Bonus d'Esquive des gants et armures équipés."""
        bonus = 0
        for eq in (self.armure_eq, self.gant_eq):
            if eq is not None:
                bonus += eq.bonus_esquive
        return bonus

    # ------------------------------------------------------------------
    # AVANCEMENT (règles BRP / RuneQuest)
    # ------------------------------------------------------------------
    def seuil_niveau(self) -> int:
        """XP nécessaires pour le prochain niveau (100 × niveau)."""
        return self.niveau * 100

    def utiliser_competence(self, nom: str, reussi: bool) -> tuple[bool, int, int]:
        """Tente d'améliorer une compétence après un jet réussi.

        Règle BRP : D100 ≤ moitié de la valeur → +1D4.
        L'Esquive est plafonnée à 85% pour éviter les combats infinis.
        Retourne (améliorée, ancienne_valeur, nouvelle_valeur).
        """
        if not reussi or nom not in self.competences:
            return False, 0, 0
        val = self.competences[nom]
        plafond = 85 if nom == "Esquive" else 100
        if val >= plafond:
            return False, val, val
        if random.randint(1, 100) <= val // 2:
            gain = random.randint(1, 4)
            self.competences[nom] = min(plafond, val + gain)
            return True, val, self.competences[nom]
        return False, val, val

    def monter_niveau(self):
        """Monte de niveau : toutes les caractéristiques augmentent (+1D3 chacune),
        PV max +1D6, MP max +1 si POW le permet. PV/MP restaurés.
        Une amélioration de compétence (+1D6, choix du joueur) est mise en attente."""
        self.niveau += 1
        # Augmentation de toutes les caractéristiques
        for attr in ("FOR", "CON", "SIZ", "DEX", "INT", "POW", "CHA"):
            gain = random.randint(1, 3)
            setattr(self, attr, getattr(self, attr) + gain)
        # PV max +1D6
        pv_gain = random.randint(1, 6)
        self.PV_max += pv_gain
        self.PV = self.PV_max
        # MP max augmente si POW le permet
        if self.POW >= 11:
            self.MP_max += 1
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
        for slot in ("arme_eq", "armure_eq", "gant_eq"):
            if data.get(slot):
                data[slot] = Equipement(**data[slot])
        p = cls(**data)
        p.armes = armes
        p.sortileges = sortileges
        return p


@dataclass
class Equipe:
    """Une équipe de personnages avec un inventaire COMMUN.

    Les objets trouvés (butins, coffres) vont dans l'inventaire partagé ;
    chaque membre équipe les objets selon les restrictions de sa classe
    et de sa force (règles RuneQuest)."""
    membres: List[Personnage] = field(default_factory=list)
    inventaire: List[Equipement] = field(default_factory=list)

    def vivants(self) -> List[Personnage]:
        return [m for m in self.membres if m.PV > 0]

    def premier_vivant(self) -> Optional[Personnage]:
        v = self.vivants()
        return v[0] if v else None

    def niveau_max(self) -> int:
        return max((m.niveau for m in self.membres), default=1)

    def est_terminee(self) -> bool:
        return not self.vivants()

    def ajouter(self, eq: Equipement):
        """Ajoute un objet trouvé à l'inventaire commun."""
        self.inventaire.append(eq)

    def equiper(self, membre: Personnage, nom_obj: str) -> str:
        """Équipe un objet de l'inventaire commun à un membre,
        en vérifiant les restrictions de classe et de force."""
        eq = next((e for e in self.inventaire if e.nom == nom_obj), None)
        if eq is None:
            return f"Objet introuvable : {nom_obj}"
        if eq.type == "conso":
            return f"{nom_obj} est un consommable : utilisez « Utiliser »."
        if eq.classes and membre.classe not in eq.classes:
            return (f"{membre.nom} ({membre.classe}) ne peut pas équiper "
                    f"{eq.nom} — réservé à : {', '.join(eq.classes)}.")
        if eq.force_min and membre.FOR < eq.force_min:
            return (f"{membre.nom} n'a pas la force requise pour {eq.nom} "
                    f"(FOR {eq.force_min} requis, vous avez {membre.FOR}).")
        self.inventaire.remove(eq)
        if eq.type == "arme":
            membre.arme_eq = eq
            if eq.nom not in membre.competences:
                membre.competences[eq.nom] = 50
            return f"{membre.nom} équipe {eq.nom} ({eq.degats})."
        if eq.type == "gant":
            membre.gant_eq = eq
            return f"{membre.nom} équipe {eq.nom} (+{eq.bonus_esquive} Esquive)."
        membre.armure_eq = eq
        return (f"{membre.nom} équipe {eq.nom} "
                f"(protection totale : {membre.protection_totale()}).")

    def utiliser_conso(self, membre: Personnage, nom_obj: str) -> str:
        """Consomme un objet de l'inventaire commun (régénère PV ou MP).
        L'objet n'est PAS consommé si son effet est nul (déjà au maximum)."""
        eq = next((e for e in self.inventaire
                   if e.nom == nom_obj and e.type == "conso"), None)
        if eq is None:
            return f"Consommable introuvable : {nom_obj}"
        if eq.effet == "pv":
            if membre.PV >= membre.PV_max:
                return (f"{membre.nom} a déjà tous ses PV "
                        f"({membre.PV}/{membre.PV_max}) — {eq.nom} non consommé.")
            avant = membre.PV
            membre.guerir(eq.valeur)
            self.inventaire.remove(eq)
            return (f"{membre.nom} boit {eq.nom} : +{membre.PV - avant} PV "
                    f"({membre.PV}/{membre.PV_max}).")
        if eq.effet == "mp_max":
            # Le cristal AUGMENTE le nombre maximum de points de mana
            membre.MP_max += eq.valeur
            membre.MP += eq.valeur
            self.inventaire.remove(eq)
            return (f"{membre.nom} brise {eq.nom} : MP max porté à "
                    f"{membre.MP_max} (MP {membre.MP}/{membre.MP_max}).")
        if membre.MP >= membre.MP_max:
            return (f"{membre.nom} a déjà tout son mana "
                    f"({membre.MP}/{membre.MP_max}) — {eq.nom} non consommé.")
        avant_mp = membre.MP
        membre.recupere_magie(eq.valeur)
        self.inventaire.remove(eq)
        return (f"{membre.nom} utilise {eq.nom} : +{membre.MP - avant_mp} MP "
                f"({membre.MP}/{membre.MP_max}).")

    def to_dict(self) -> Dict[str, Any]:
        return {"membres": [m.to_dict() for m in self.membres],
                "inventaire": [asdict(e) for e in self.inventaire]}

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Equipe":
        membres = [Personnage.from_dict(m) for m in data.get("membres", [])]
        inventaire = [Equipement(**e) for e in data.get("inventaire", [])]
        return cls(membres=membres, inventaire=inventaire)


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
        "pv": 6, "armure": 2, "arme": ("Dague", "1D4+1"), "comp": 70, "xp": 40,
    },
    "Loup géant": {
        "classe": Classes.VOYOU, "carac": (14, 12, 12, 16, 8, 10, 6),
        "pv": 8, "armure": 0, "arme": ("Morsures", "1D6+1"), "comp": 75, "xp": 50,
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
    p.competences = {nom_arme: comp, "Esquive": max(20, comp - 40)}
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
    environnement: str = "salle"  # "foret", "cave", "grotte", "salle"
    contenu: Optional[Equipement] = None  # pour les coffres : objet à obtenir


ENVIRONNEMENTS = ["foret", "cave", "grotte", "salle"]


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
        # Environnement dominant du donjon (toutes les salles en héritent,
        # avec une petite variation possible)
        dominant = random.choice(ENVIRONNEMENTS)
        for i in range(n - 1):
            roll = random.random()
            ratio = i / max(1, n - 1)
            env = dominant if random.random() < 0.7 else random.choice(ENVIRONNEMENTS)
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
                self.salles.append(Salle(TYPE_COMBAT, f"Rencontre : {noms}!", monos,
                                         environnement=env))
            elif roll < 0.8:
                contenu = _tirer_contenu_coffre()
                self.salles.append(Salle(
                    TYPE_TREASURE,
                    f"Un coffre au trésor contient : {contenu.nom}"
                    f"{contenu.restrictions_texte()}!",
                    [], environnement=env, contenu=contenu))
            else:
                self.salles.append(Salle(TYPE_PIEGE, "Un piège sur le passage !", [],
                                         environnement=env))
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
                                 [creer_monstre(boss, niveau)],
                                 environnement=dominant))

    def salle_courante(self) -> Optional[Salle]:
        if self.index < len(self.salles):
            return self.salles[self.index]
        return None

    def avancer(self):
        self.index += 1

    def termine(self) -> bool:
        return self.index >= len(self.salles)


def _tirer_contenu_coffre() -> Equipement:
    """Tire le contenu d'un coffre au trésor (toujours un objet)."""
    roll = random.random()
    if roll < 0.30:
        return random.choice(random.choice([ARMES_TREASURE, ARMURES_TREASURE]))
    if roll < 0.50:
        return random.choice(GANTS_TREASURE)
    return random.choice(CONSOMABLES)


def ouvrir_coffre(equipe: "Equipe", salle: "Salle | None" = None) -> str:
    """Ouvre un coffre au trésor : l'inventaire COMMUN reçoit les objets,
    les effets personnels vont au meneur (premier vivant).
    Si la salle est fournie, son contenu prédéfini est utilisé."""
    hero = equipe.premier_vivant()
    if hero is None:
        return "Personne pour ouvrir le coffre."
    if salle is not None and salle.contenu is not None:
        eq = salle.contenu
        equipe.ajouter(eq)
        if eq.type == "conso":
            return (f"Coffre ouvert : {eq.nom} ({label_effet(eq)} +{eq.valeur}) "
                    f"ajouté à l'inventaire commun.")
        return (f"Coffre ouvert : {eq.nom}{eq.restrictions_texte()} "
                f"ajouté à l'inventaire commun. Équipez-le depuis l'inventaire.")
    roll = random.random()
    if roll < 0.25:
        # Arme ou armure à équiper depuis l'inventaire commun
        table = random.choice([ARMES_TREASURE, ARMURES_TREASURE])
        eq = random.choice(table)
        equipe.ajouter(eq)
        detail = (f"({eq.degats})" if eq.type == "arme"
                  else f"(+{eq.protection} protection)")
        return (f"Coffre : vous trouvez {eq.nom} {detail}{eq.restrictions_texte()}! "
                f"Équipez-le depuis l'inventaire commun.")
    elif roll < 0.40:
        # Gant (bonus Esquive) ou consommable PV/MP
        if random.random() < 0.5:
            eq = random.choice(GANTS_TREASURE)
            equipe.ajouter(eq)
            return (f"Coffre : vous trouvez {eq.nom} "
                    f"(+{eq.bonus_esquive} Esquive){eq.restrictions_texte()}! "
                    f"Équipez-le depuis l'inventaire commun.")
        eq = random.choice(CONSOMABLES)
        equipe.ajouter(eq)
        return (f"Coffre : vous trouvez {eq.nom} "
                f"({eq.effet.upper()} +{eq.valeur})! Utilisez-le depuis "
                f"l'inventaire commun.")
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

    def __init__(self, heroes: List[Personnage], ennemis: List[Personnage],
                 inventaire: Optional[List[Equipement]] = None,
                 environnement: str = "salle"):
        self.heroes = heroes
        self.ennemis = ennemis
        self.tour = 0
        self.xp_par_ennemi = 50
        self.environnement = environnement
        # Inventaire COMMUN de l'équipe : les butins y vont
        self.inventaire = inventaire if inventaire is not None else []

    def _vivants(self, liste: List[Personnage]) -> List[Personnage]:
        return [p for p in liste if p.PV > 0]

    def actions_disponibles(self, hero: Personnage) -> List[Dict[str, Any]]:
        """Liste les actions que le héros peut choisir à ce tour.

        cible_type : "ennemi" (attaques, sorts offensifs), "allié" (soins), None.
        """
        actions: List[Dict[str, Any]] = []
        armes = list(hero.armes)
        if hero.arme_eq is not None and all(
                a.nom != hero.arme_eq.nom for a in armes):
            armes.append(hero.arme_eq.en_arme())
        for arme in armes:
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
            "label": "Défendre (+10 Esquive jusqu'au prochain tour)",
            "disponible": True,
        })
        # Consommables de l'inventaire COMMUN utilisables en combat
        for eq in self.inventaire:
            if eq.type != "conso":
                continue
            actions.append({
                "type": "conso", "eq_nom": eq.nom,
                "cible_type": "allié" if eq.effet == "pv" else None,
                "label": f"Utiliser : {eq.nom} ({label_effet(eq)} +{eq.valeur})",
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
            messages.append(f"{hero.nom} se défend (+10 Esquive).")
        elif t == "conso":
            eq = next((e for e in self.inventaire
                       if e.nom == action["eq_nom"] and e.type == "conso"), None)
            if eq is None:
                messages.append("Objet introuvable dans l'inventaire commun.")
            elif eq.effet == "pv":
                messages.append(self._utiliser_conso_combat(eq, cible or hero))
            else:
                messages.append(self._utiliser_conso_combat(eq, hero))
        return messages

    def _utiliser_conso_combat(self, eq: Equipement, cible: Personnage) -> str:
        """Utilise un consommable en combat : régénère PV ou incrémente MP.
        L'objet n'est pas consommé si l'effet est nul (déjà au maximum)."""
        if eq.effet == "pv":
            if cible.PV >= cible.PV_max:
                return (f"{cible.nom} a déjà tous ses PV "
                        f"({cible.PV}/{cible.PV_max}) — {eq.nom} non utilisé.")
            avant = cible.PV
            cible.guerir(eq.valeur)
            self.inventaire.remove(eq)
            return (f"{cible.nom} regagne +{cible.PV - avant} PV avec {eq.nom} "
                    f"({cible.PV}/{cible.PV_max}).")
        if eq.effet == "mp_max":
            # Le cristal AUGMENTE le maximum de mana du lanceur
            cible.MP_max += eq.valeur
            cible.MP += eq.valeur
            self.inventaire.remove(eq)
            return (f"{cible.nom} brise {eq.nom} : MP max porté à "
                    f"{cible.MP_max} (MP {cible.MP}/{cible.MP_max}).")
        if cible.MP >= cible.MP_max:
            return (f"{cible.nom} a déjà tout son mana "
                    f"({cible.MP}/{cible.MP_max}) — {eq.nom} non utilisé.")
        avant = cible.MP
        cible.recupere_magie(eq.valeur)
        self.inventaire.remove(eq)
        return (f"{cible.nom} regagne +{cible.MP - avant} MP avec {eq.nom} "
                f"({cible.MP}/{cible.MP_max}).")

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
        """Répartit l'XP entre tous les héros vivants, avec butin possible."""
        if attaquant not in self.heroes:
            return ""
        gain_total = victime.xp_valeur
        vivants = [h for h in self.heroes if h.PV > 0]
        if not vivants:
            vivants = [attaquant]
        part = max(1, gain_total // len(vivants))
        msgs = []
        for h in vivants:
            niveaux = h.gagner_xp(part)
            msgs.append(f"{h.nom} +{part} XP ({h.xp}/{h.seuil_niveau()})")
            if niveaux:
                msgs.append(f"★ {h.nom} PASSE AU NIVEAU {h.niveau}! ★")
        msg = f" XP réparti: {' | '.join(msgs)}."
        butin = butin_monstre(victime.niveau)
        if butin:
            self.inventaire.append(butin)
            if butin.type == "conso":
                msg += f" Butin : {butin.nom} ({butin.effet.upper()} +{butin.valeur})."
            else:
                msg += f" Butin : {butin.nom} à équiper !"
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

        # Le défenseur peut esquiver (+10 s'il était en position défensive,
        # + bonus des gants/armures équipés). Esquive effective plafonnée à 85%.
        comp_esquive = defenseur.competences.get("Esquive", 25)
        bonus_def = 10 if defenseur.defend else 0
        bonus_eq = defenseur.bonus_esquive_total()
        mod_esquive = defenseur.DEX - 10 + bonus_def + bonus_eq
        esquive_effectif = min(85, comp_esquive + mod_esquive)
        esquive, d100_def = defenseur.jet(esquive_effectif)
        if esquive:
            amp, av, ap = defenseur.utiliser_competence("Esquive", True)
            note_e = f" — Esquive de {defenseur.nom} progresse : {av}% → {ap}%" if amp else ""
            return (f"{attaquant.nom} touche {defenseur.nom} mais esquive! "
                    f"(attaque D100={d100}, esquive D100={d100_def}/{esquive_effectif}){note_e}")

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

        # Jet de sort : taux de succès élevé (~95%), échec ~1/20
        cible_sort = min(95, 85 + lanceur.INT)
        reussi, d100 = lanceur.jet(cible_sort)
        if not reussi:
            lanceur.MP -= sort.cout_pow // 2  # Échec à mi-côt
            return f"{lanceur.nom} rate {sort.nom} (D100={d100}/{cible_sort})! MP perdu: {sort.cout_pow // 2}"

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


SAUVEGARDE_AUTO = os.path.join(
    os.path.expanduser("~"), ".rpg_runequest_sauvegarde.json")


def sauvegarde_auto(equipe: "Equipe", filename: str = SAUVEGARDE_AUTO) -> bool:
    """Sauvegarde automatique de l'équipe (membres + inventaire commun)."""
    try:
        with open(filename, "w", encoding="utf-8") as f:
            json.dump({"equipe": equipe.to_dict()}, f, ensure_ascii=False, indent=2)
        return True
    except OSError:
        return False


def charger_auto(filename: str = SAUVEGARDE_AUTO) -> Optional["Equipe"]:
    """Charge la sauvegarde automatique si elle existe."""
    if not os.path.exists(filename):
        return None
    try:
        with open(filename, "r", encoding="utf-8") as f:
            data = json.load(f)
        if data and "equipe" in data:
            return Equipe.from_dict(data["equipe"])
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return None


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
    if p.armure_eq is not None:
        print(f"Armure équipée : {p.armure_eq.nom}")
    if p.gant_eq is not None:
        print(f"Gants équipés : {p.gant_eq.nom}")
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
    print()


def _desc_obj(eq: Equipement) -> str:
    """Description d'un objet d'inventaire avec restrictions."""
    if eq.type == "arme":
        detail = eq.degats
    elif eq.type == "conso":
        detail = f"{label_effet(eq)} +{eq.valeur}"
    elif eq.type == "gant":
        detail = f"+{eq.bonus_esquive} Esquive"
        if eq.protection:
            detail += f", +{eq.protection} prot."
    else:
        detail = f"+{eq.protection} prot."
        if eq.bonus_esquive:
            detail += f", +{eq.bonus_esquive} Esquive"
    return f"{eq.nom} ({eq.type}, {detail}){eq.restrictions_texte()}"


def afficher_inventaire(equipe: "Equipe"):
    """Affiche l'inventaire COMMUN de l'équipe."""
    print(f"\n--- Inventaire COMMUN de l'équipe ({len(equipe.inventaire)} objets) ---")
    if not equipe.inventaire:
        print("  (vide)")
        return
    for i, eq in enumerate(equipe.inventaire, 1):
        print(f"  {i}. {_desc_obj(eq)}")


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


def combat_interactif(heroes: List[Personnage], ennemis: List[Personnage],
                      inventaire: Optional[List[Equipement]] = None):
    combat = Combat(heroes, ennemis, inventaire=inventaire)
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


def gerer_equipement_interactif(equipe: "Equipe"):
    """Gère l'inventaire COMMUN : équipe un objet à un membre ou consomme.
    Les restrictions de classe et de force sont vérifiées par Equipe.equiper."""
    if not equipe.inventaire:
        return
    afficher_inventaire(equipe)
    print("\nMembres :")
    for i, m in enumerate(equipe.membres, 1):
        print(f"  {i}. {m.nom} ({m.classe}, FOR {m.FOR})")
    choix_m = input("Pour quel membre ? (numéro, Entrée pour passer): ")
    if not choix_m.strip():
        return
    try:
        membre = equipe.membres[int(choix_m) - 1]
    except (ValueError, IndexError):
        print("Choix invalide.")
        return
    choix = input("Objet (numéro, Entrée pour passer): ")
    if not choix.strip():
        return
    try:
        eq = equipe.inventaire[int(choix) - 1]
    except (ValueError, IndexError):
        print("Choix invalide.")
        return
    if eq.type == "conso":
        print(equipe.utiliser_conso(membre, eq.nom))
    else:
        print(equipe.equiper(membre, eq.nom))


def explorer_donjon(equipe: "Equipe"):
    """Parcourt un donjon salle par salle avec toute l'équipe."""
    donjon = Donjon(equipe.niveau_max())
    print(f"\n🗝 Vous entrez dans un donjon de {len(donjon.salles)} salles!")
    while not donjon.termine():
        salle = donjon.salle_courante()
        print(f"\n{'='*50}\n  SALLE {donjon.index + 1}/{len(donjon.salles)} — {salle.description}\n{'='*50}")
        if salle.type in (TYPE_COMBAT, TYPE_BOSS):
            combat_interactif(equipe.membres, salle.monstres,
                              inventaire=equipe.inventaire)
        else:
            meneur = equipe.premier_vivant()
            if meneur is None:
                break
            if salle.type == TYPE_TREASURE:
                print(ouvrir_coffre(equipe, salle))
            elif salle.type == TYPE_PIEGE:
                print(defuser_piege(menteur))
        if equipe.est_terminee():
            print("\nVotre équipe est à terre... Les ténèbres du donjon vous engloutissent. FIN.")
            return
        for h in equipe.membres:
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
            equipe = Equipe(membres=menu_equipe())

            print("\n1. Combat rapide (monstres adaptés à votre niveau)")
            print("2. Explorer un donjon")
            mode = input("Choix: ")

            if mode == "2":
                explorer_donjon(equipe)
            else:
                niveau = equipe.niveau_max()
                types = types_monstres_pour_niveau(niveau)
                monos = [creer_monstre(random.choice(types), niveau)
                         for _ in range(2)]
                print(f"\nDes monstres surgissent: {', '.join(m.nom for m in monos)}!")
                combat_interactif(equipe.membres, monos,
                                  inventaire=equipe.inventaire)

            for h in equipe.membres:
                choisir_ameliorations_interactif(h)
            gerer_equipement_interactif(equipe)

            if input("\nSauvegarder? (o/n): ").lower() == "o":
                sauvegarder({"equipe": equipe.to_dict()})

        elif choix == "2":
            data = charger()
            if data and "equipe" in data:
                equipe = Equipe.from_dict(data["equipe"])
                for h in equipe.membres:
                    afficher_personnage(h)
                afficher_inventaire(equipe)
            input("\nEntrée pour continuer...")

        elif choix == "3":
            print("Au revoir, aventuriers!")
            break
        else:
            print("Choix invalide.")


if __name__ == "__main__":
    main()
