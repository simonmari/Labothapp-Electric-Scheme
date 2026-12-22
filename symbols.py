# -*- coding: utf-8 -*-
"""Bibliothèque de symboles (norme IEC / NF) et symboles personnels.

Un symbole = primitives de dessin (coordonnées locales, grille de 10) + bornes + comportement.
Primitives : ["L",x1,y1,x2,y2,o] ligne, ["R",x,y,w,h,o] rectangle, ["C",cx,cy,r,o] cercle,
["O",x,y,w,h,o] ellipse, ["A",cx,cy,r,debut,etendue,o] arc, ["T",x,y,texte,taille,o] texte,
["P",[[x,y],...],o] polyligne. o : {"when": "closed"/"open"/"a"/"b"/"on", "dash", "fill", "w", "closed"}.
"""
import json
import os

APP_DIR = os.path.dirname(os.path.abspath(__file__))
CUSTOM_FILE = os.path.join(APP_DIR, "symboles_perso.json")


def L(x1, y1, x2, y2, **o): return ["L", x1, y1, x2, y2, o]
def R(x, y, w, h, **o): return ["R", x, y, w, h, o]
def C(cx, cy, r, **o): return ["C", cx, cy, r, o]
def O(x, y, w, h, **o): return ["O", x, y, w, h, o]
def A(cx, cy, r, start, span, **o): return ["A", cx, cy, r, start, span, o]
def T(x, y, s, size=8, **o): return ["T", x, y, s, size, o]
def P(pts, closed=False, **o): return ["P", [list(p) for p in pts], dict(o, closed=closed)]


# ---------------------------------------------------------------- briques de dessin

def stubs(x):
    return [L(x, -20, x, -8), L(x, 8, x, 20)]


def blade_no(x):
    return [L(x, 8, x - 9, -10, when="open"), L(x, 8, x - 2, -8, when="closed")]


def blade_nc(x):
    return [L(x, -8, x + 6, -8), L(x, 8, x + 6, -9, when="closed"), L(x, 8, x - 8, -10, when="open")]


def pole_no(x): return stubs(x) + blade_no(x)
def pole_nc(x): return stubs(x) + blade_nc(x)
def pole_contactor(x): return pole_no(x) + [A(x, -5, 3, 0, 180)]
def pole_breaker(x): return pole_no(x) + [L(x - 3, -11, x + 3, -5), L(x - 3, -5, x + 3, -11)]
def pole_disc(x): return pole_no(x) + [L(x - 4, -8, x + 4, -8)]


def pole_thermal(x):
    return [L(x, -20, x, -8), P([(x, -8), (x - 5, -8), (x - 5, 0), (x + 5, 0), (x + 5, 8), (x, 8)]), L(x, 8, x, 20)]


def pole_fuse(x):
    return [L(x, -20, x, 20), R(x - 5, -12, 10, 24)]


PHASE_COLORS = ["#8B4513", "#111111", "#808080", "#1E64DC"]   # L1 marron, L2 noir, L3 gris, N bleu
PHASE_LABELS_4P = ["L1", "L2", "L3", "N"]


def colored(prims, col):
    """Colore un groupe de primitives (la couleur reste visible hors simulation)."""
    for p in prims:
        if isinstance(p[-1], dict):
            p[-1]["col"] = col
    return prims


def phase_poles(fn, xs):
    """Pôles d'un appareil 3P+N : chaque pôle (L1, L2, L3, N) a sa couleur."""
    return sum((colored(fn(x), PHASE_COLORS[i]) for i, x in enumerate(xs)), [])


def link(xs):
    return [L(-5, 0, max(xs) - 5, 0, dash=True)] if len(xs) > 1 else []


ACT = {
    "push": [L(-5, 0, -16, 0, dash=True), L(-16, -6, -16, 6), L(-16, -6, -20, -6), L(-16, 6, -20, 6)],
    "toggle": [L(-5, 0, -16, 0, dash=True), L(-16, 0, -22, -7), L(-22, -7, -18, -7)],
    "estop": [L(-5, 0, -16, 0, dash=True), L(-16, -7, -16, 7), A(-16, 0, 7, 90, 180)],
    "limit": [L(-5, 0, -16, 0, dash=True), P([(-16, -6), (-24, 0), (-16, 6)], closed=True)],
    "rotary": [L(-5, 0, -16, 0, dash=True), L(-16, -6, -22, 6), L(-22, -6, -16, 6)],
}


def pins_poles(xs, names):
    """Bornes pour des pôles verticaux : names = [(haut, bas), ...]."""
    t, poles = [], []
    for x, (a, b) in zip(xs, names):
        t += [[a, x, -20, "N"], [b, x, 20, "S"]]
        poles.append([a, b])
    return t, poles


PSPEC = {
    "V": ("Tension nominale (V)", ["12", "24", "48", "230", "400"]),
    "P": ("Puissance (W)", None),
    "In": ("Calibre (A)", ["1", "2", "3", "4", "6", "10", "13", "16", "20", "25", "32", "40", "50", "63", "80", "100",
                           "125", "160"]),
    "cat": ("Catégorie d'emploi", ["AC-1", "AC-3", "AC-4", "AC-7a", "AC-15", "DC-1", "DC-3"]),
    "courbe": ("Courbe", ["B", "C", "D"]),
    "IDn": ("Sensibilité (mA)", ["10", "30", "300"]),
    "Ir": ("Réglage thermique (A)", None),
    "t": ("Temporisation (s)", None),
    "Vp": ("Tension primaire (V)", ["230", "400"]),
    "Vs": ("Tension secondaire (V)", ["5", "12", "24", "48", "230"]),
    "couleur": ("Couleur", ["vert", "rouge", "orange", "blanc", "bleu", "jaune"]),
    "num": ("Numéros", None),
    "nom": ("Nom du renvoi", None),
    "appareil": ("Appareil branché (W)", None),
}

SYMBOLS = {}


def add(id, name, cat, prefix, kind, g, t, params=None, **extra):
    s = dict(id=id, name=name, cat=cat, prefix=prefix, kind=kind, g=g, t=t, params=params or {})
    s.update(extra)
    SYMBOLS[id] = s


# ---------------------------------------------------------------- alimentation
add("res3", "Réseau triphasé 400 V + N", "Alimentation", "G", "supply3",
    [R(-50, -30, 100, 30), T(0, -20, "Réseau 400 V 3~+N", 8)] +
    [L(x, 0, x, 10) for x in (-40, -20, 0, 20, 40)] +
    [T(x, -6, n, 6) for x, n in zip((-40, -20, 0, 20, 40), ("L1", "L2", "L3", "N", "PE"))],
    [[n, x, 10, "S"] for x, n in zip((-40, -20, 0, 20, 40), ("L1", "L2", "L3", "N", "PE"))])
add("res1", "Réseau monophasé 230 V", "Alimentation", "G", "supply1",
    [R(-30, -30, 60, 30), T(0, -20, "Réseau 230 V", 8)] +
    [L(x, 0, x, 10) for x in (-20, 0, 20)] + [T(x, -6, n, 6) for x, n in zip((-20, 0, 20), ("L", "N", "PE"))],
    [[n, x, 10, "S"] for x, n in zip((-20, 0, 20), ("L1", "N", "PE"))])
add("terre", "Prise de terre", "Alimentation", "", "earth",
    [L(0, -20, 0, 0), L(-10, 0, 10, 0), L(-6, 4, 6, 4), L(-2, 8, 2, 8)], [["PE", 0, -20, "N"]])
add("transfo", "Transformateur", "Alimentation", "T", "transfo",
    [C(0, -8, 9), C(0, 8, 9), L(-10, -30, -10, -20), L(-10, -20, -5, -15), L(10, -30, 10, -20), L(10, -20, 5, -15),
     L(-10, 30, -10, 20), L(-10, 20, -5, 15), L(10, 30, 10, 20), L(10, 20, 5, 15)],
    [["P1", -10, -30, "N"], ["P2", 10, -30, "N"], ["S1", -10, 30, "S"], ["S2", 10, 30, "S"]],
    {"Vp": "230", "Vs": "24", "P": "100"})
add("alimdc", "Alimentation 24 V continu", "Alimentation", "U", "psu",
    [R(-20, -20, 40, 40), L(-20, 20, 20, -20), T(-9, -9, "~", 9), T(9, 9, "=", 9),
     L(-10, -30, -10, -20), L(10, -30, 10, -20), L(-10, 20, -10, 30), L(10, 20, 10, 30),
     T(-15, 26, "+", 7), T(15, 26, "−", 7)],
    [["L", -10, -30, "N"], ["N", 10, -30, "N"], ["+", -10, 30, "S"], ["-", 10, 30, "S"]], {"Vs": "24", "P": "60"})

# ---------------------------------------------------------------- protection
for np_, label, xs, names in (
        (1, "1P", [0], [("1", "2")]),
        (2, "1P+N", [0, 20], [("1", "2"), ("N1", "N2")]),
        (3, "3P", [0, 20, 40], [("1", "2"), ("3", "4"), ("5", "6")]),
        (4, "3P+N", [0, 20, 40, 60], [("1", "2"), ("3", "4"), ("5", "6"), ("N1", "N2")])):
    t, poles = pins_poles(xs, names)
    g = (phase_poles(pole_breaker, xs) if np_ == 4 else sum((pole_breaker(x) for x in xs), [])) + link(xs)
    add(f"disj{np_}", f"Disjoncteur {label}", "Protection", "Q", "breaker", g, t,
        {"In": "16" if np_ <= 2 else "20", "courbe": "C"}, poles=poles)
    if np_ in (2, 4):
        gd = (phase_poles(pole_no, xs) if np_ == 4 else sum((pole_no(x) for x in xs), [])) + link(xs) + \
            [O(-6, 8, max(xs) + 12, 8)]
        add(f"diff{np_}", f"Interrupteur différentiel {label}", "Protection", "Q", "rcd", gd, t,
            {"IDn": "30", "In": "40"}, poles=poles)
        gdd = g + [O(-6, 10, max(xs) + 12, 7)]
        add(f"ddiff{np_}", f"Disjoncteur différentiel {label}", "Protection", "Q", "breaker", gdd, t,
            {"In": "16" if np_ == 2 else "20", "courbe": "C", "IDn": "30"}, poles=poles)
t, poles = pins_poles([0], [("1", "2")])
add("fusible", "Fusible", "Protection", "F", "fuse", pole_fuse(0), t, {"In": "10"}, poles=poles)
t, poles = pins_poles([0, 20, 40], [("1", "2"), ("3", "4"), ("5", "6")])
add("relth", "Relais thermique 3P", "Protection", "F", "thermal",
    sum((pole_thermal(x) for x in (0, 20, 40)), []) + [R(-10, -12, 60, 24, dash=True)], t, {"Ir": "4"},
    poles=poles, role="master")
add("discmot", "Disjoncteur moteur 3P", "Protection", "Q", "breaker",
    sum((pole_breaker(x) for x in (0, 20, 40)), []) + link([0, 20, 40]) +
    [R(-10, 12, 60, 6)], t, {"In": "6", "courbe": "D"}, poles=poles)
add("sect3", "Sectionneur 3P", "Protection", "Q", "switch",
    sum((pole_disc(x) for x in (0, 20, 40)), []) + link([0, 20, 40]) + ACT["toggle"], t, {}, poles=poles,
    contact="NO", act="toggle")

t4, p4 = pins_poles([0, 20, 40, 60], [("1", "2"), ("3", "4"), ("5", "6"), ("N1", "N2")])
add("sect4", "Sectionneur 3P+N", "Protection", "Q", "switch",
    phase_poles(pole_disc, [0, 20, 40, 60]) + link([0, 20, 40, 60]) + ACT["toggle"], t4, {}, poles=p4,
    contact="NO", act="toggle")

# ---------------------------------------------------------------- commande
t1, p1 = pins_poles([0], [("13", "14")])
t2, p2 = pins_poles([0], [("11", "12")])
add("bpno", "Bouton poussoir NO (marche)", "Commande", "S", "switch", pole_no(0) + ACT["push"], t1, {},
    poles=p1, contact="NO", act="momentary")
add("bpnc", "Bouton poussoir NF (arrêt)", "Commande", "S", "switch", pole_nc(0) + ACT["push"], t2, {},
    poles=p2, contact="NC", act="momentary")
add("au", "Arrêt d'urgence", "Commande", "S", "switch", pole_nc(0) + ACT["estop"], t2, {},
    poles=p2, contact="NC", act="toggle")
add("fdc", "Fin de course NO", "Commande", "S", "switch", pole_no(0) + ACT["limit"], t1, {},
    poles=p1, contact="NO", act="momentary")
add("sel", "Commutateur 2 positions", "Commande", "S", "switch", pole_no(0) + ACT["rotary"], t1, {},
    poles=p1, contact="NO", act="toggle")
add("inter", "Interrupteur simple", "Domestique", "S", "switch", pole_no(0) + ACT["toggle"],
    *pins_poles([0], [("1", "2")]), contact="NO", act="toggle")
SYMBOLS["inter"]["poles"] = [["1", "2"]]
SYMBOLS["inter"]["params"] = {}
add("vav", "Va-et-vient", "Domestique", "S", "spdt",
    [L(0, 20, 0, 8), L(-10, -20, -10, -8), L(10, -20, 10, -8), L(0, 8, -10, -8, when="a"), L(0, 8, 10, -8, when="b"),
     L(-2, 0, -16, 0, dash=True), L(-16, 0, -22, -7)],
    [["C", 0, 20, "S"], ["1", -10, -20, "N"], ["2", 10, -20, "N"]], act="toggle")
add("perm", "Permutateur", "Domestique", "S", "cross",
    [L(-10, -20, -10, -8), L(10, -20, 10, -8), L(-10, 8, -10, 20), L(10, 8, 10, 20),
     L(-10, -8, -10, 8, when="a"), L(10, -8, 10, 8, when="a"),
     L(-10, -8, 10, 8, when="b"), L(10, -8, -10, 8, when="b"), L(-12, 0, -22, 0, dash=True), L(-22, 0, -26, -6)],
    [["1", -10, -20, "N"], ["2", 10, -20, "N"], ["3", -10, 20, "S"], ["4", 10, 20, "S"]], act="toggle")
add("bpdom", "Bouton poussoir (télérupteur)", "Domestique", "S", "switch", pole_no(0) + ACT["push"],
    [["1", 0, -20, "N"], ["2", 0, 20, "S"]], {}, poles=[["1", "2"]], contact="NO", act="momentary")

# ---------------------------------------------------------------- bobines (maîtres)
coil_base = [R(-12, -8, 24, 16), L(0, -20, 0, -8), L(0, 8, 0, 20)]
coil_t = [["A1", 0, -20, "N"], ["A2", 0, 20, "S"]]
add("km", "Bobine de contacteur", "Relais et contacteurs", "KM", "coil", coil_base, coil_t,
    {"V": "230"}, mode="normal", role="master")
add("ka", "Bobine de relais", "Relais et contacteurs", "KA", "coil", coil_base, coil_t,
    {"V": "24"}, mode="normal", role="master")
add("kton", "Relais temporisé travail", "Relais et contacteurs", "KA", "coil",
    coil_base + [L(-12, -8, -4, 8), L(-12, 8, -4, -8), L(-4, -8, -4, 8)], coil_t,
    {"V": "230", "t": "3"}, mode="ton", role="master")
add("ktoff", "Relais temporisé repos", "Relais et contacteurs", "KA", "coil",
    coil_base + [R(-12, -8, 8, 16, fill="black")], coil_t, {"V": "230", "t": "3"}, mode="toff", role="master")
add("telerupt", "Télérupteur (bobine)", "Domestique", "KL", "coil",
    coil_base + [P([(-8, 4), (-4, 4), (-4, -4), (4, -4), (4, 4), (8, 4)])], coil_t, {"V": "230"},
    mode="impulse", role="master")
add("minut", "Minuterie (bobine)", "Domestique", "KT", "coil",
    coil_base + [C(0, 0, 5), L(0, 0, 0, -4), L(0, 0, 3, 0)], coil_t, {"V": "230", "t": "10"},
    mode="stair", role="master")

# ---------------------------------------------------------------- contacts (esclaves)
add("cno", "Contact NO (13-14)", "Contacts (esclaves)", "KM", "contact", pole_no(0), t1, {"num": "13-14"},
    poles=p1, contact="NO", role="slave")
add("cnc", "Contact NF (21-22)", "Contacts (esclaves)", "KM", "contact", pole_nc(0),
    [["21", 0, -20, "N"], ["22", 0, 20, "S"]], {"num": "21-22"}, poles=[["21", "22"]], contact="NC", role="slave")
add("cco", "Contact inverseur (11-12-14)", "Contacts (esclaves)", "KA", "contact",
    [L(0, 20, 0, 8), L(-10, -20, -10, -8), L(10, -20, 10, -8), L(10, -8, 4, -8),
     L(0, 8, 5, -9, when="open"), L(0, 8, -10, -8, when="closed")],
    [["11", 0, 20, "S"], ["14", -10, -20, "N"], ["12", 10, -20, "N"]], {"num": "11-12-14"},
    poles=[["11", "14"]], contact="CO", role="slave")
add("cpuis", "Contacts de puissance 3P", "Contacts (esclaves)", "KM", "contact",
    sum((pole_contactor(x) for x in (0, 20, 40)), []) + link([0, 20, 40]),
    *pins_poles([0, 20, 40], [("1", "2"), ("3", "4"), ("5", "6")]), contact="NO", role="slave")
SYMBOLS["cpuis"]["poles"] = [["1", "2"], ["3", "4"], ["5", "6"]]
SYMBOLS["cpuis"]["params"] = {"num": "1-2/3-4/5-6"}
add("cpuis4", "Contacteur 3P+N (contacts de puissance)", "Contacts (esclaves)", "KM", "contact",
    phase_poles(pole_contactor, [0, 20, 40, 60]) + link([0, 20, 40, 60]),
    *pins_poles([0, 20, 40, 60], [("1", "2"), ("3", "4"), ("5", "6"), ("N1", "N2")]), contact="NO", role="slave")
SYMBOLS["cpuis4"]["poles"] = [["1", "2"], ["3", "4"], ["5", "6"], ["N1", "N2"]]
SYMBOLS["cpuis4"]["params"] = {"num": "1-2/3-4/5-6/N1-N2"}
add("cthno", "Contact thermique NF (95-96)", "Contacts (esclaves)", "F", "contact",
    pole_nc(0) + [L(-5, 0, -14, 0, dash=True), P([(-14, -5), (-20, -5), (-20, 5), (-14, 5)])],
    [["95", 0, -20, "N"], ["96", 0, 20, "S"]], {"num": "95-96"}, poles=[["95", "96"]], contact="NC", role="slave")

# ---------------------------------------------------------------- récepteurs
lamp_g = [C(0, 0, 8), L(-5.6, -5.6, 5.6, 5.6), L(-5.6, 5.6, 5.6, -5.6), L(0, -20, 0, -8), L(0, 8, 0, 20)]
two = [["1", 0, -20, "N"], ["2", 0, 20, "S"]]
add("lampe", "Lampe", "Récepteurs", "E", "lamp", lamp_g, two, {"V": "230", "P": "60"})
add("voyant", "Voyant lumineux", "Récepteurs", "H", "lamp", lamp_g, [["X1", 0, -20, "N"], ["X2", 0, 20, "S"]],
    {"V": "230", "P": "2", "couleur": "vert"})
add("mot3", "Moteur triphasé", "Récepteurs", "M", "motor3",
    [C(0, 10, 20), T(0, 4, "M", 11), T(0, 18, "3~", 8),
     L(-20, -20, -20, -14), L(-20, -14, -10, -7.3), L(0, -20, 0, -10), L(20, -20, 20, -14), L(20, -14, 10, -7.3),
     L(30, 10, 20, 10)],
    [["U", -20, -20, "N"], ["V", 0, -20, "N"], ["W", 20, -20, "N"], ["PE", 30, 10, "E"]], {"V": "400", "P": "1500"})
add("mot1", "Moteur monophasé", "Récepteurs", "M", "motor1",
    [C(0, 10, 16), T(0, 5, "M", 10), T(0, 16, "1~", 7), L(-10, -20, -10, -2.5), L(10, -20, 10, -2.5),
     L(30, 10, 16, 10)],
    [["1", -10, -20, "N"], ["2", 10, -20, "N"], ["PE", 30, 10, "E"]], {"V": "230", "P": "500"})
add("radiat", "Radiateur / résistance", "Récepteurs", "E", "load",
    [R(-12, -10, 24, 20), L(-8, 10, 0, -10), L(0, 10, 8, -10), L(0, -20, 0, -10), L(0, 10, 0, 20), L(30, 0, 12, 0)],
    [["1", 0, -20, "N"], ["2", 0, 20, "S"], ["PE", 30, 0, "E"]], {"V": "230", "P": "1500"}, look="heater")
add("sonnerie", "Sonnerie", "Récepteurs", "H", "load",
    [A(0, 4, 10, 0, 180), L(-10, 4, 10, 4), L(-10, -20, -10, 4), L(10, -20, 10, 4)],
    [["1", -10, -20, "N"], ["2", 10, -20, "N"]], {"V": "230", "P": "10"}, look="bell")
add("evanne", "Électrovanne", "Récepteurs", "Y", "load",
    coil_base + [L(-12, 8, 12, -8)], two, {"V": "24", "P": "8"}, look="valve")
add("prise", "Prise de courant 2P+T", "Domestique", "XS", "socket",
    [A(0, -2, 12, 180, 180), L(-12, -2, 12, -2), L(-10, -20, -10, -2), L(10, -20, 10, -2), L(0, -20, 0, -14),
     L(0, -14, 0, 10)],
    [["L", -10, -20, "N"], ["PE", 0, -20, "N"], ["N", 10, -20, "N"]], {"In": "16", "appareil": "2000"},
    act="toggle")

# ---------------------------------------------------------------- raccordement
add("borne", "Borne", "Raccordement", "X", "borne", [C(0, 0, 4), L(0, -10, 0, -4), L(0, 4, 0, 10)],
    [["a", 0, -10, "N"], ["b", 0, 10, "S"]], {"num": "1"})
# Renvois de folio comme dans QElectroTech : un « folio suivant » (le circuit part vers un autre folio)
# est lié à un seul « folio précédent » (le circuit arrive d'un autre folio), par leur nom.
add("fsuiv", "Renvoi folio suivant", "Raccordement", "", "link",
    [P([(0, -8), (42, -8), (52, 0), (42, 8), (0, 8)], closed=True)], [["1", 0, 0, "W"]], {"nom": "A"},
    link="next", name_at=(23, 0))
add("fprec", "Renvoi folio précédent", "Raccordement", "", "link",
    [P([(-52, -8), (-10, -8), (0, 0), (-10, 8), (-52, 8)], closed=True)], [["1", 0, 0, "E"]], {"nom": "A"},
    link="prev", name_at=(-29, 0))
# ancien renvoi sans sens : n'est plus proposé, converti à l'ouverture (model.migrate_links)
add("renvoi", "Renvoi de folio (ancien)", "Raccordement", "", "link",
    [P([(0, 0), (8, -8), (50, -8), (50, 8), (8, 8)], closed=True)], [["1", 0, 0, "W"]], {"nom": "A"},
    hidden=True, name_at=(29, 0))

# ---------------------------------------------------------------- matériel complémentaire
# Alimentations continues
for _id, _v, _p in (("alim12", "12", "30"), ("alim5", "5", "15")):
    add(_id, f"Alimentation {_v} V continu", "Alimentation", "U", "psu", SYMBOLS["alimdc"]["g"], SYMBOLS["alimdc"]["t"],
        {"Vs": _v, "P": _p})

# Protection : 2P, différentiels 3P, sectionneurs 1P / 1P+N
_t2p, _p2p = pins_poles([0, 20], [("1", "2"), ("3", "4")])
add("disj2p", "Disjoncteur 2P", "Protection", "Q", "breaker",
    sum((pole_breaker(x) for x in (0, 20)), []) + link([0, 20]), _t2p, {"In": "16", "courbe": "C"}, poles=_p2p)
_t3p, _p3p = pins_poles([0, 20, 40], [("1", "2"), ("3", "4"), ("5", "6")])
add("diff3", "Interrupteur différentiel 3P", "Protection", "Q", "rcd",
    sum((pole_no(x) for x in (0, 20, 40)), []) + link([0, 20, 40]) + [O(-6, 8, 52, 8)], _t3p,
    {"IDn": "30", "In": "40"}, poles=_p3p)
add("ddiff3", "Disjoncteur différentiel 3P", "Protection", "Q", "breaker",
    sum((pole_breaker(x) for x in (0, 20, 40)), []) + link([0, 20, 40]) + [O(-6, 10, 52, 7)], _t3p,
    {"In": "20", "courbe": "C", "IDn": "30"}, poles=_p3p)
add("sect1", "Sectionneur 1P", "Protection", "Q", "switch", pole_disc(0) + ACT["toggle"], t1, {},
    poles=p1, contact="NO", act="toggle")
add("sect2", "Sectionneur 1P+N", "Protection", "Q", "switch",
    sum((pole_disc(x) for x in (0, 20)), []) + link([0, 20]) + ACT["toggle"], _t2p, {}, poles=_p2p,
    contact="NO", act="toggle")

# Contacteur monophasé
add("cpuis2", "Contacteur 1P+N (contacts de puissance)", "Contacts (esclaves)", "KM", "contact",
    sum((pole_contactor(x) for x in (0, 20)), []) + link([0, 20]), _t2p, {"num": "1-2/3-4"}, contact="NO",
    role="slave", poles=_p2p)

# Commande et détecteurs (sortie à contact : un clic en simulation bascule l'état)
add("fdcnc", "Fin de course NF", "Commande", "S", "switch", pole_nc(0) + ACT["limit"], t2, {}, poles=p2,
    contact="NC", act="momentary")
add("cle", "Commutateur à clé", "Commande", "S", "switch", pole_no(0) + ACT["rotary"] + [C(-27, 0, 2)], t1, {},
    poles=p1, contact="NO", act="toggle")
for _id, _name, _txt in (("thermo", "Thermostat", "θ"), ("presso", "Pressostat", "p"),
                         ("flot", "Interrupteur à flotteur", "F"), ("prox", "Détecteur de présence", "D")):
    add(_id, _name, "Commande", "B" if _id != "thermo" else "S", "switch",
        pole_no(0) + [L(-5, 0, -16, 0, dash=True), R(-26, -7, 10, 14), T(-21, 0, _txt, 9)], t1, {}, poles=p1,
        contact="NO", act="toggle")
add("inter2", "Interrupteur bipolaire", "Domestique", "S", "switch",
    sum((pole_no(x) for x in (0, 20)), []) + link([0, 20]) + ACT["toggle"], _t2p, {}, poles=_p2p, contact="NO",
    act="toggle")

# Récepteurs
add("ventilo", "Ventilateur", "Récepteurs", "M", "load",
    [C(0, 0, 13), L(0, 0, 0, -9), L(0, 0, 8, 5), L(0, 0, -8, 5), L(0, -20, 0, -13), L(0, 13, 0, 20), L(30, 0, 13, 0)],
    [["1", 0, -20, "N"], ["2", 0, 20, "S"], ["PE", 30, 0, "E"]], {"V": "230", "P": "40"}, look="fan")
add("pompe", "Pompe", "Récepteurs", "M", "load",
    [C(0, 0, 13), T(0, 0, "P", 11), L(0, -20, 0, -13), L(0, 13, 0, 20), L(30, 0, 13, 0)],
    [["1", 0, -20, "N"], ["2", 0, 20, "S"], ["PE", 30, 0, "E"]], {"V": "230", "P": "750"}, look="pump")
add("chauffeeau", "Chauffe-eau", "Récepteurs", "E", "load",
    [R(-14, -12, 28, 24), L(-9, 8, -5, -8), L(-5, -8, -1, 8), L(-1, 8, 3, -8), L(3, -8, 7, 8),
     L(0, -20, 0, -12), L(0, 12, 0, 20), L(30, 0, 14, 0)],
    [["1", 0, -20, "N"], ["2", 0, 20, "S"], ["PE", 30, 0, "E"]], {"V": "230", "P": "2000"}, look="heater")
add("gyro", "Gyrophare", "Récepteurs", "H", "lamp", lamp_g + [L(-12, 12, 12, 12)], [["X1", 0, -20, "N"], ["X2", 0, 20, "S"]],
    {"V": "24", "P": "10", "couleur": "orange"})

# Calibre des sectionneurs ; calibre, catégorie d'emploi et tension de bobine des contacteurs
for _id in ("sect1", "sect2", "sect3", "sect4"):
    SYMBOLS[_id]["params"] = {"In": "32"}
for _id in ("cpuis", "cpuis2", "cpuis4"):
    SYMBOLS[_id]["params"] = {"In": "25", "cat": "AC-3", "num": SYMBOLS[_id]["params"].get("num", "")}
    SYMBOLS[_id]["contactor"] = True

BUILTIN_IDS = list(SYMBOLS)

# Comportements possibles pour un symbole personnel
CUSTOM_BEHAVIOURS = [
    ("aucun", "Aucun (dessin seulement)"),
    ("load", "Récepteur (2 premières bornes)"),
    ("lamp", "Lampe (2 premières bornes)"),
    ("contact_no", "Contact NO esclave (2 premières bornes)"),
    ("contact_nc", "Contact NF esclave (2 premières bornes)"),
    ("button_no", "Bouton poussoir NO"),
    ("button_nc", "Bouton poussoir NF"),
    ("switch", "Interrupteur"),
]


def custom_to_symbol(c):
    """Transforme la définition sauvegardée d'un symbole personnel en symbole utilisable."""
    s = dict(id=c["id"], name=c["name"], cat="Mes symboles", prefix=c.get("prefix", "X"),
             g=c["g"], t=c["t"], params={}, custom=True, behaviour=c.get("behaviour", "aucun"))
    b = s["behaviour"]
    pins = [t[0] for t in c["t"]]
    pole = [pins[:2]] if len(pins) >= 2 else []
    if b in ("load", "lamp") and pole:
        s.update(kind="load" if b == "load" else "lamp", params={"V": c.get("V", "230"), "P": c.get("P", "60")})
    elif b in ("contact_no", "contact_nc") and pole:
        s.update(kind="contact", poles=pole, contact="NO" if b == "contact_no" else "NC", role="slave",
                 params={"num": ""})
    elif b in ("button_no", "button_nc") and pole:
        s.update(kind="switch", poles=pole, contact="NO" if b == "button_no" else "NC", act="momentary")
    elif b == "switch" and pole:
        s.update(kind="switch", poles=pole, contact="NO", act="toggle")
    else:
        s.update(kind="custom")
    return s


def load_custom():
    for k in [k for k, v in SYMBOLS.items() if v.get("custom")]:
        del SYMBOLS[k]
    if not os.path.exists(CUSTOM_FILE):
        return []
    try:
        with open(CUSTOM_FILE, encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        return []
    for c in data:
        SYMBOLS[c["id"]] = custom_to_symbol(c)
    return data


def save_custom(data):
    tmp = CUSTOM_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, CUSTOM_FILE)
    load_custom()


def get(sym_id):
    return SYMBOLS.get(sym_id)


def bbox(sym):
    """Rectangle englobant (x0, y0, x1, y1) en coordonnées locales."""
    xs, ys = [], []
    for p in sym["g"]:
        k = p[0]
        if k == "L":
            xs += [p[1], p[3]]; ys += [p[2], p[4]]
        elif k in ("R", "O"):
            xs += [p[1], p[1] + p[3]]; ys += [p[2], p[2] + p[4]]
        elif k in ("C", "A"):
            xs += [p[1] - p[3], p[1] + p[3]]; ys += [p[2] - p[3], p[2] + p[3]]
        elif k == "T":
            w = len(p[3]) * p[4] * 0.35
            xs += [p[1] - w, p[1] + w]; ys += [p[2] - p[4] * 0.6, p[2] + p[4] * 0.6]
        elif k == "P":
            xs += [q[0] for q in p[1]]; ys += [q[1] for q in p[1]]
    for t in sym["t"]:
        xs.append(t[1]); ys.append(t[2])
    if not xs:
        return (-10, -10, 10, 10)
    return (min(xs), min(ys), max(xs), max(ys))


load_custom()
