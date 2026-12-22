# -*- coding: utf-8 -*-
"""Import des projets QElectroTech (.qet) vers le format de l'éditeur.

Les dessins d'origine des symboles sont conservés. Quand un symbole est reconnu
(bobine, contact, bouton, voyant, moteur, disjoncteur…), il reçoit le comportement
du symbole équivalent de la bibliothèque : il devient simulable.
"""
import copy
import hashlib
import html
import itertools
import math
import re
import xml.etree.ElementTree as ET

import model as M
import symbols as S
from i18n import tr

ORIENT = {"n": "N", "s": "S", "e": "E", "w": "W", "0": "N", "1": "E", "2": "S", "3": "W"}
DVEC = {"N": (0, -1), "S": (0, 1), "E": (1, 0), "W": (-1, 0)}
FILL = {"black": "black", "white": "#FFFFFF", "red": "#E02020", "green": "#20A040", "blue": "#2050D0",
        "gray": "#909090", "grey": "#909090", "brun": "#8B4513", "yellow": "#E8D000", "cyan": "#20C0C0",
        "magenta": "#C020C0", "lightgray": "#D0D0D0", "orange": "#F08000", "purple": "#8020A0",
        "darkgray": "#606060"}


class Report:
    def __init__(self):
        self.folios = self.elements = self.wires = self.simulable = self.notes = self.decor = self.lost = 0
        self.drawing_only = {}
        self.warnings = []

    def text(self):
        lines = [tr("{0} folio(s), {1} élément(s), {2} fil(s) importés.").format(self.folios, self.elements, self.wires),
                 tr("{0} élément(s) reconnus et simulables.").format(self.simulable)]
        if self.decor:
            lines.append(tr("{0} dessin(s) sans borne (cadres, rails, étiquettes) repris tels quels.").format(self.decor))
        if self.lost:
            lines.append(tr("{0} fil(s) ignorés : ils touchent un élément absent du fichier.").format(self.lost))
        if self.drawing_only:
            top = sorted(self.drawing_only.items(), key=lambda kv: -kv[1])
            n = sum(self.drawing_only.values())
            lines.append(tr("{0} élément(s) gardés en dessin seulement (non reconnus) : ").format(n) +
                         ", ".join(f"{k} ×{v}" for k, v in top[:6]) + (" …" if len(top) > 6 else ""))
        lines += self.warnings[:5]
        return "\n".join(lines)


# ---------------------------------------------------------------- outils XML

def fnum(v, d=0.0):
    try:
        return float(str(v).replace(",", "."))
    except (TypeError, ValueError):
        return d


def plain(text):
    """Texte brut à partir du HTML riche de Qt."""
    if not text:
        return ""
    if "<" in text:
        text = re.sub(r"(?is)<(style|head)[^>]*>.*?</\1>", "", text)
        text = re.sub(r"(?i)<br\s*/?>|</p>", "\n", text)
        text = re.sub(r"<[^>]+>", "", text)
    return html.unescape(text).strip()


def collection_index(root):
    """{'embed://import/a/b.elmt': <definition>}"""
    out = {}
    coll = root.find("collection")
    if coll is None:
        return out

    def walk(node, path):
        for c in node:
            if c.tag == "category":
                walk(c, path + [c.get("name", "")])
            elif c.tag == "element":
                d = c.find("definition")
                if d is not None:
                    out["embed://" + "/".join(path + [c.get("name", "")])] = d

    walk(coll, [])
    return out


def def_names(d):
    names = {}
    ns = d.find("names")
    if ns is not None:
        for n in ns.findall("name"):
            names[n.get("lang", "")] = (n.text or "").strip()
    return names


def style_opts(st):
    o = {}
    for part in (st or "").split(";"):
        if ":" not in part:
            continue
        k, v = [x.strip() for x in part.split(":", 1)]
        if k == "line-style" and v in ("dashed", "dotted", "dashdotted"):
            o["dash"] = True
        elif k == "line-weight":
            o["w"] = {"none": 0.01, "thin": 0.8, "hight": 2.4, "eleve": 3.2}.get(v)
            if o["w"] is None:
                del o["w"]
        elif k == "filling" and v in FILL:
            o["fill"] = FILL[v]
    return o


def parse_definition(d):
    """Primitives (format de symbols.py), bornes [(x, y, dir, nom)] et textes [(x, y, texte)]."""
    g, terms, texts = [], [], []
    desc = d.find("description")
    if desc is None:
        return g, terms, texts
    for p in desc:
        a = p.attrib
        o = style_opts(a.get("style"))
        t = p.tag
        if t == "line":
            g.append(["L", fnum(a.get("x1")), fnum(a.get("y1")), fnum(a.get("x2")), fnum(a.get("y2")), o])
        elif t == "rect":
            g.append(["R", fnum(a.get("x")), fnum(a.get("y")), fnum(a.get("width")), fnum(a.get("height")), o])
        elif t == "circle":
            r = fnum(a.get("diameter")) / 2
            g.append(["C", fnum(a.get("x")) + r, fnum(a.get("y")) + r, r, o])
        elif t == "ellipse":
            g.append(["O", fnum(a.get("x")), fnum(a.get("y")), fnum(a.get("width")), fnum(a.get("height")), o])
        elif t == "arc":
            x, y, w, h = (fnum(a.get(k)) for k in ("x", "y", "width", "height"))
            st, sp = fnum(a.get("start")), fnum(a.get("angle"))
            if abs(w - h) < 0.5:
                g.append(["A", x + w / 2, y + h / 2, w / 2, st, sp, o])
            else:
                n = max(4, int(abs(sp) / 10))
                pts = []
                for i in range(n + 1):
                    ang = math.radians(st + sp * i / n)
                    pts.append([x + w / 2 + w / 2 * math.cos(ang), y + h / 2 - h / 2 * math.sin(ang)])
                g.append(["P", pts, dict(o, closed=False)])
        elif t == "polygon":
            pts, i = [], 1
            while a.get(f"x{i}") is not None:
                pts.append([fnum(a.get(f"x{i}")), fnum(a.get(f"y{i}"))])
                i += 1
            if len(pts) >= 2:
                g.append(["P", pts, dict(o, closed=a.get("closed", "true") != "false")])
        elif t in ("text", "dynamic_text"):
            s = plain(a.get("text") or (p.findtext("text") or ""))
            if s:
                size = fnum(a.get("size"), 0) or 7
                f = a.get("font", "")
                if f and "," in f:
                    size = fnum(f.split(",")[1], size) or size
                x, y = fnum(a.get("x")), fnum(a.get("y"))
                # QET : (x, y) = début de la ligne de base ; ici : centre du texte
                g.append(["T", x + len(s) * size * 0.3, y - size * 0.35, s, size, {}])
                texts.append((x + len(s) * size * 0.3, y - size * 0.35, s))
        elif t == "terminal":
            terms.append((fnum(a.get("x")), fnum(a.get("y")), ORIENT.get(a.get("orientation", "n"), "N"),
                          (a.get("name") or "").strip(), a.get("uuid") or ""))
    return g, terms, texts


# ---------------------------------------------------------------- reconnaissance

def norm(s):
    s = s.lower()
    for a, b in (("é", "e"), ("è", "e"), ("ê", "e"), ("à", "a"), ("ç", "c"), ("ô", "o"), ("î", "i"), ("û", "u")):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]+", " ", s)


def kind_info(d):
    ki = {}
    k = d.find("kindInformations")
    if k is not None:
        for x in k.findall("kindInformation"):
            ki[x.get("name")] = (x.text or "").strip()
    return ki


RULES = [  # (mots-clés, {nombre de bornes: symbole natif}) ; le premier qui correspond gagne
    (("source phase", "src p ", "arrivee phase"), {1: "@L1"}),
    (("source neutre", "src n ", "arrivee neutre"), {1: "@N"}),
    (("protection electrique",), {1: "terre"}),
    (("src 3p", "source tri", "reseau tri", "alimentation tri", "3 phase supply", "three phase supply"), {5: "res3", 4: "res3"}),
    (("src 1p", "source mono", "reseau mono", "single phase supply", "source monophase"), {3: "res1", 2: "res1"}),
    (("telerupteur", "impulse relay"), {2: "telerupt"}),
    (("minuterie",), {2: "minut"}),
    (("relais thermique", "thermal overload", "relais therm"), {6: "relth"}),
    (("differentiel", "ddr", "rcd", "residual", " 30ma", " 300ma", " 500ma"), {4: "diff2", 8: "diff4"}),
    (("disjoncteur", "breaker", "magneto", "disjonct"), {2: "disj1", 4: "disj2", 6: "disj3", 8: "disj4"}),
    (("fusible", "fuse"), {2: "fusible", 0: "fusible"}),
    (("sectionneur", "disconnector", "isolator"), {6: "sect3", 8: "sect4", 0: "sect3"}),
    (("transfo", "transformer"), {4: "transfo"}),
    (("alimentation 24", "alimentation dc", "power supply", "psu", "redresseur"), {4: "alimdc"}),
    (("arret d urgence", "arret urgence", " au ", " au elmt", "emergency", "coup de poing"), {2: "au"}),
    (("commutateur", "selecteur", "selector", "tournant", "rotary"), {2: "sel"}),
    (("fin de course", "fin course", "limit switch"), {2: "@FDC"}),
    (("pressostat", "thermostat", "flotteur", "niveau", "level switch", "pressure switch", "detecteur",
      "capteur tor", "contact de position", "hygrostat", "debitmetre tor", "flow switch"), {2: "@TOG"}),
    (("poussoir", "push button", "pushbutton", "bouton"), {2: "@BP"}),
    (("contact puissance", "contact de puissance", "contact auxiliaire", "contact simple", "contact no",
      "contact nf", "contact na", "contact nc", "contact inverseur", "contact temporise"),
     {2: "@C", 3: "cco", 6: "cpuis", 8: "cpuis4"}),
    (("tempo travail", "temporisee au travail", "retard a l appel", "on delay"), {2: "kton"}),
    (("tempo repos", "temporisee au repos", "retard a la chute", "off delay"), {2: "ktoff"}),
    (("bobine", " coil", "relais", "contacteur", "relay"), {2: "km"}),
    (("va et vient", "two way"), {3: "vav"}),
    (("permutateur", "intermediate"), {4: "perm"}),
    (("interrupteur", "switch"), {2: "inter"}),
    (("contact",), {2: "@C", 3: "cco"}),
    (("voyant", "signal", "indicator", "pilot light"), {2: "voyant"}),
    (("point lumineux", "lampe", "lamp", "eclairage", "luminaire", "lumiere", "spot", "hublot", "applique",
      "plafonnier", "baes"), {2: "lampe"}),
    (("moteur", "motor"), {3: "mot3", 4: "mot3", 2: "mot1"}),
    (("prise", "socket", "outlet", "pc16", "pc mono", "pc 2p"), {3: "prise"}),
    (("sonnerie", "buzzer", "bell", "klaxon", "sirene", "carillon"), {2: "sonnerie"}),
    (("radiateur", "chauffage", "chauffant", "heater", "convecteur", "lave linge", "machine a laver", "lave vaisselle",
      "seche linge", "plaque", "four ", "cuisson", "chaudiere", "chauffe eau", "cumulus", "vmc", "ventil",
      "refrigerateur", "frigo", "congelateur", "hotte", "lavavajillas"), {2: "radiat", 3: "radiat"}),
    (("electrovanne", "solenoid valve", "valve"), {2: "evanne"}),
    (("borne", "terminal block", "barette", "barrette", "barre d", "interconnexion", "bornier", "connexion",
      "jonction", "junction", " bod "), {0: "borne"}),
    (("connecteur", "connector"), {1: "borne", 2: "borne"}),  # un connecteur multibroche ne relie pas ses broches
    (("terre", "earth", "ground"), {1: "terre"}),
    (("folio precedent", "previous report", "previous_report"), {1: "fprec"}),
    (("renvoi", "report", "reference folio", "folio suivant"), {1: "fsuiv"}),
]


def guess_native(d, type_path, nterm):
    """Identifiant du symbole natif équivalent (ou code « @… »), sinon None. 0 = tout nombre de bornes."""
    lt = d.get("link_type") or "simple"
    ki = kind_info(d)
    names = def_names(d)
    words = " " + norm(" ".join([names.get("fr", ""), names.get("en", ""), type_path.rsplit("/", 1)[-1]])) + " "

    def has(*ks):
        return any(k in words for k in ks)

    nc = has(" nc ", " nf ", "ouverture", "normally closed", " repos ") and not has(" no ", " na ")
    if lt in ("next_report", "previous_report"):   # renvois QElectroTech : même sens ici
        return "fsuiv" if lt == "next_report" else "fprec"
    if lt == "terminal":
        return "terre" if has("terre", "earth", "ground") and nterm == 1 else "borne"
    if lt == "slave":
        st = ki.get("state", "NO")
        if nterm == 3 or st == "SW":
            return "cco" if nterm == 3 else None
        if nterm >= 4 and nterm % 2 == 0:
            return "cpuis4" if nterm == 8 else "cpuis"
        if nterm == 2:
            return "cnc" if st == "NC" else "cno"
        return None
    rule_hit = None
    first = norm(names.get("fr") or names.get("en") or "").strip()
    if first.startswith(("voyant", "signal lamp", "indicator")) and nterm == 2:
        return "voyant"
    for keys, by_n in RULES:  # d'abord : bon type ET bon nombre de bornes ; sinon : premier bon type
        if has(*keys):
            sid = by_n.get(nterm) or by_n.get(0)
            if sid:
                rule_hit = sid
                break
            if rule_hit is None:
                rule_hit = by_n.get(max(by_n))
    if lt == "master" and ki.get("type") == "protection" and (
            rule_hit is None or S.get(rule_hit) is None or S.get(rule_hit)["kind"] not in ("thermal", "breaker", "rcd")):
        if True:
            if has("differentiel", "ddr", "residual") or re.search(r"\d+ ?ma\b", words):
                rule_hit = {4: "diff2", 8: "diff4"}.get(nterm)
            else:
                rule_hit = {2: "disj1", 4: "disj2", 6: "disj3", 8: "disj4"}.get(nterm)
    elif lt == "master" and rule_hit is None and nterm == 2 and ki.get("type") in (None, "", "coil"):
        rule_hit = "km"
    if rule_hit == "@BP":
        return "bpnc" if nc else "bpno"
    if rule_hit == "@TOG":  # capteur tout-ou-rien : clic = changement d'état du procédé
        return "au" if nc else "sel"
    if rule_hit == "@FDC":
        return "bpnc" if nc else "fdc"
    if rule_hit == "@C":
        return "cnc" if nc else "cno"
    return rule_hit


def ratings(d, type_path):
    """Calibre et sensibilité lus dans le nom (ex. « MFS716 16A », « 30mA »)."""
    names = def_names(d) if d is not None else {}
    return ratings_text(" ".join([names.get("fr", ""), names.get("en", ""), type_path.rsplit("/", 1)[-1]]))


def ratings_text(txt):
    txt = (txt or "").lower()
    out = {}
    m = re.search(r"(\d+)\s*ma\b", txt)
    if m:
        out["IDn"] = m.group(1)
    m = re.search(r"(?<![\d/])(\d{1,3})\s*a\b", txt)
    if m:
        out["In"] = m.group(1)
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(k?)w\b", txt)
    if m:
        out["P"] = f"{float(m.group(1).replace(',', '.')) * (1000 if m.group(2) else 1):g}"
    return out


def match_terminals(qterms, qtexts, native_t, labels_only=False):
    """Associe chaque borne native (liste t de symbols.py) à une borne QET.
    Retourne ([index QET], coût) ou (None, inf)."""
    n = len(native_t)
    if n == 0 or (len(qterms) != n and not labels_only):
        return None, math.inf
    names = [t[0] for t in native_t]
    assign = [None] * n
    used = set()
    # 1) même nom
    for i, nm in enumerate(names):
        for j, q in enumerate(qterms):
            if j not in used and q[3] and q[3].upper() == nm.upper():
                assign[i] = j
                used.add(j)
                break
    # 2) texte du dessin écrit juste à côté de la borne
    for i, nm in enumerate(names):
        if assign[i] is not None:
            continue
        best = None
        for j, q in enumerate(qterms):
            if j in used:
                continue
            for (tx, ty, s) in qtexts:
                if nm.upper() in [x.strip().upper().replace("−", "-") for x in s.split("\n")]:
                    dd = math.hypot(tx - q[0], ty - q[1])
                    if dd < 24 and (best is None or dd < best[0]):
                        best = (dd, j)
        if best:
            assign[i] = best[1]
            used.add(best[1])
    rest_i = [i for i in range(n) if assign[i] is None]
    rest_j = [j for j in range(len(qterms)) if j not in used]
    if not rest_i:
        return assign, 0.0
    if labels_only:
        return None, math.inf

    # 3) position relative (après mise à l'échelle des deux nuages de points)
    def normed(pts):
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        return [((p[0] - min(xs)) / w if w > 1e-6 else 0.0, (p[1] - min(ys)) / h if h > 1e-6 else 0.0)
                for p in pts], w, h

    A, wa, ha = normed([(native_t[i][1], native_t[i][2]) for i in rest_i])
    B, wb, hb = normed([(qterms[j][0], qterms[j][1]) for j in rest_j])
    if (wa > 1e-6) != (wb > 1e-6) and (ha > 1e-6) != (hb > 1e-6):
        B = [(y, x) for x, y in B]  # même alignement mais pivoté de 90°
    m = len(rest_i)

    def cost_of(perm):
        c = 0.0
        for k in range(m):
            c += math.hypot(A[k][0] - B[perm[k]][0], A[k][1] - B[perm[k]][1])
            if native_t[rest_i[k]][3] != qterms[rest_j[perm[k]]][2]:
                c += 0.05  # léger bonus quand la borne part dans le même sens
        return c

    if m <= 7:
        best = min(itertools.permutations(range(m)), key=cost_of)
    else:
        best, free = [], set(range(m))
        for k in range(m):
            j = min(free, key=lambda jj: math.hypot(A[k][0] - B[jj][0], A[k][1] - B[jj][1]))
            best.append(j)
            free.discard(j)
    for k, i in enumerate(rest_i):
        assign[i] = rest_j[best[k]]
    return assign, cost_of(best)


def label_near(q, qtexts, dmax=24):
    best = None
    for tx, ty, txt in qtexts:
        for line in txt.split("\n"):
            lab = line.strip().upper().replace("−", "-")
            if lab and len(lab) <= 3:
                d = math.hypot(tx - q[0], ty - q[1])
                if d < dmax and (best is None or d < best[0]):
                    best = (d, lab)
    return best[1] if best else None


def pair_poles(qterms):
    """Bornes appariées haut/bas (même abscisse) -> [(j_haut, j_bas)] triées de gauche à droite, sinon None."""
    if not qterms or len(qterms) % 2:
        return None
    vert = all(q[2] in ("N", "S") for q in qterms)
    hor = all(q[2] in ("E", "W") for q in qterms)
    if not (vert or hor):
        return None
    ax, other, first = (0, 1, "N") if vert else (1, 0, "W")
    tops = sorted([j for j, q in enumerate(qterms) if q[2] == first], key=lambda j: qterms[j][ax])
    bots = [j for j, q in enumerate(qterms) if q[2] != first]
    if len(tops) != len(bots):
        return None
    pairs = []
    for jt in tops:
        jb = min(bots, key=lambda j: abs(qterms[j][ax] - qterms[jt][ax]))
        if abs(qterms[jb][ax] - qterms[jt][ax]) > 3:
            return None
        bots.remove(jb)
        pairs.append((jt, jb))
    return pairs


def adapt(native, qterms, qtexts):
    """Adapte le symbole natif aux bornes QET. Retourne (t natif adapté, [nom par index QET], poles) ou None."""
    base = S.get(native)
    nt = [list(t) for t in base["t"]]
    n = len(qterms)
    bridges = []
    # même nombre de bornes
    assign, cost = match_terminals(qterms, qtexts, nt)
    best = (cost, nt, assign) if assign else None
    # le natif a une borne PE que le dessin QET n'a pas
    if len(nt) == n + 1 and any(t[0] == "PE" for t in nt):
        sub = [t for t in nt if t[0] != "PE"]
        a2, c2 = match_terminals(qterms, qtexts, sub)
        if a2 and (best is None or c2 < best[0]):
            best = (c2, sub, a2)
    # le dessin QET a une borne en plus (PE d'un récepteur, 3e borne d'une borne de raccordement)
    if n == len(nt) + 1 and not any(t[0] == "PE" for t in nt):
        extra_name = "c" if base["kind"] == "borne" else "PE"
        for jx in range(n):
            rest = [q for j, q in enumerate(qterms) if j != jx]
            a2, c2 = match_terminals(rest, qtexts, nt)
            if not a2:
                continue
            near_pe = any(s.strip().upper() in ("PE", "T") and math.hypot(tx - qterms[jx][0], ty - qterms[jx][1]) < 18
                          for tx, ty, s in qtexts)
            c2 -= 0.5 if near_pe else 0
            if best is None or c2 < best[0]:
                idx = [j for j in range(n) if j != jx]
                q = qterms[jx]
                best = (c2, nt + [[extra_name, q[0], q[1], q[2]]], [idx[i] for i in a2] + [jx])
    if best is None and n > len(nt):
        core = [t for t in nt if t[0] != "PE"]
        for cand in (nt, core):
            a2, _c2 = match_terminals(qterms, qtexts, cand, labels_only=True)
            if a2:
                used = set(a2)
                idx = [j for j in range(n) if j not in used]
                names_taken = {t[0] for t in cand}
                extra = []
                for k, j in enumerate(idx):
                    lab = label_near(qterms[j], qtexts)
                    if lab and lab in {t[0] for t in nt}:  # même étiquette qu'une borne : borne doublée
                        m = 2
                        while f"{lab}{m}" in names_taken:
                            m += 1
                        nm = f"{lab}{m}" if lab in names_taken else lab
                        if nm != lab:
                            bridges.append([lab, nm])
                    else:
                        nm = f"x{k + 1}"
                    names_taken.add(nm)
                    extra.append([nm] + list(qterms[j][:3]))
                best = (0.0, cand + extra, a2 + idx)
                break
    if best:
        _c, t, assign = best
        qn = [None] * n
        for i, j in enumerate(assign):
            qn[j] = t[i][0]
        return [[t[i][0], qterms[j][0], qterms[j][1], qterms[j][2]] for i, j in enumerate(assign)], qn, None, bridges
    # bornes de raccordement : n'importe quel nombre (toutes reliées entre elles)
    if base["kind"] == "borne" and n >= 1:
        qn = ["a", "b"] + [f"c{i}" for i in range(1, n - 1)]
        return [[qn[j], q[0], q[1], q[2]] for j, q in enumerate(qterms)], qn[:n], None, []
    # appareils multipolaires : un pôle par paire de bornes haut/bas
    if base["kind"] in ("fuse", "breaker", "rcd", "switch", "contact") and base.get("poles"):
        pairs = pair_poles(qterms)
        if pairs and (base["kind"] != "rcd" or len(pairs) >= 2):
            qn = [None] * n
            poles = []
            for k, (jt, jb) in enumerate(pairs):
                qn[jt], qn[jb] = str(2 * k + 1), str(2 * k + 2)
                poles.append([qn[jt], qn[jb]])
            return [[qn[j], q[0], q[1], q[2]] for j, q in enumerate(qterms)], qn, poles, []
    return None


# ---------------------------------------------------------------- construction des symboles

def scale_prims(g, k):
    if k == 1:
        return copy.deepcopy(g)
    out = []
    for p in g:
        p = copy.deepcopy(p)
        t = p[0]
        if t in ("L", "R", "O"):
            p[1:5] = [v * k for v in p[1:5]]
        elif t == "C":
            p[1:4] = [v * k for v in p[1:4]]
        elif t == "A":
            p[1:4] = [v * k for v in p[1:4]]
        elif t == "T":
            p[1], p[2], p[4] = p[1] * k, p[2] * k, max(4, p[4] * k)
        elif t == "P":
            p[1] = [[q[0] * k, q[1] * k] for q in p[1]]
        out.append(p)
    return out


def build_symbol(type_path, d, k, project_syms, report):
    """Crée (ou réutilise) le symbole importé ; renvoie (id, [nom de borne par index QET], natif)."""
    key = f"{type_path}|{k:.4f}"
    sid = "qet_" + hashlib.sha1(key.encode("utf-8")).hexdigest()[:12]
    if sid in project_syms:
        s = project_syms[sid]
        return sid, s["_qnames"], s.get("native")
    if d is not None:
        g, qterms, qtexts = parse_definition(d)
        names = def_names(d)
        title = names.get("fr") or names.get("en") or next(iter(names.values()), "") or type_path.rsplit("/", 1)[-1]
    else:
        g, qterms, qtexts, title = [["R", -10, -10, 20, 20, {}], ["T", 0, 0, "?", 9, {}]], [], [], type_path
    native = guess_native(d, type_path, len(qterms)) if d is not None else None
    forced = None
    if native in ("@L1", "@N"):  # arrivée phase ou neutre seule (schémas domestiques)
        forced, native = native[1:], "res1"
    adapted = None
    if native and S.get(native):
        if forced and len(qterms) == 1:
            q = qterms[0]
            adapted = ([[forced, q[0], q[1], q[2]]], [forced], None, [])
        else:
            adapted = adapt(native, qterms, qtexts)
    if not adapted:
        native = None
    # petit trait entre le point de raccordement et le dessin (comme dans QElectroTech)
    for (x, y, dr, *_r) in qterms:
        dx, dy = DVEC[dr]
        g.append(["L", x, y, x - dx * 4, y - dy * 4, {}])
    g = scale_prims(g, k)
    if native:
        base = S.get(native)
        t_ad, qnames, poles, bridges = adapted
        t = [[nm, int(round(x * k)), int(round(y * k)), dr] for nm, x, y, dr in t_ad]
        sym = {kk: copy.deepcopy(v) for kk, v in base.items() if kk not in ("id", "name", "cat", "g", "t", "look")}
        if poles is not None:
            sym["poles"] = poles
        if bridges:
            sym["bridges"] = bridges
        names_present = {x[0] for x in t}
        if sym.get("poles"):
            sym["poles"] = [pl for pl in sym["poles"] if all(n in names_present for n in pl)]
        if sym.get("kind") == "borne":
            sym["params"] = dict(sym.get("params", {}), num="")
        st = kind_info(d).get("state") if d is not None else None
        if sym.get("kind") == "contact" and sym.get("contact") in ("NO", "NC") and st in ("NO", "NC"):
            sym["contact"] = st
        sym["params"] = dict(sym.get("params", {}))
        for kk, v in ratings(d, type_path).items():
            if kk in sym["params"]:
                sym["params"][kk] = v
    else:
        qnames = [None] * len(qterms)
        seen = set()
        for j, q in enumerate(qterms):
            nm = q[3] if q[3] and q[3] not in seen else str(j + 1)
            while nm in seen:
                nm += "'"
            seen.add(nm)
            qnames[j] = nm
        t = [[qnames[j], int(round(q[0] * k)), int(round(q[1] * k)), q[2]] for j, q in enumerate(qterms)]
        sym = dict(kind="custom", params={}, prefix="")
    sym.update(id=sid, name=title, cat="Importé (QElectroTech)", g=g, t=t, imported=True, native=native,
               _qnames=qnames)
    project_syms[sid] = sym
    S.SYMBOLS[sid] = sym
    return sid, qnames, native


# ---------------------------------------------------------------- lecture d'un projet

def element_info(e, kind=""):
    info = {}
    ei = e.find("elementInformations")
    if ei is not None:
        for x in ei.findall("elementInformation"):
            info[x.get("name")] = plain(x.text or "")
    lab = info.get("label", "")
    if not lab or "%" in lab:
        for dt in e.iter("dynamic_elmt_text"):
            if (dt.findtext("info_name") or "") == "label" and (dt.findtext("text") or "").strip():
                lab = plain(dt.findtext("text"))
                break
    if "%" in lab:
        lab = ""
    texts = [plain(dt.findtext("text") or "") for dt in e.iter("dynamic_elmt_text")]
    texts += [plain(x.get("text", "")) for x in e.iter("input")]
    mark = MARK_LAMP if kind == "lamp" else MARK
    if not lab or mark.fullmatch(lab):
        # anciens fichiers : le champ « label » contient un numéro de borne ; le vrai repère est un texte libre
        cand = next((t for t in texts if TAG.fullmatch(t) and not mark.fullmatch(t)), "")
        lab = cand or ("" if mark.fullmatch(lab or "") else lab)
    info["label"] = lab
    marks = sorted({t for t in texts if re.fullmatch(r"\d{1,3}", t)}, key=int)
    info["marks"] = "-".join(marks) if 2 <= len(marks) <= 3 else ""
    return info


MARK = re.compile(r"\d{1,3}|A\d|[LT]\d|PE|N")
MARK_LAMP = re.compile(r"\d{1,3}|A\d|[LTX]\d|PE|N")
TAG = re.compile(r"-?[A-Z]{1,4}\d{1,3}[A-Z]?(\.\d+)?")


def clean_tag(lab):
    lab = (lab or "").strip().replace("\n", " ")
    return lab[1:] if lab.startswith("-") else lab


def rotate(x, y, rot):
    a = math.radians(rot)
    c, s = round(math.cos(a)), round(math.sin(a))
    return x * c - y * s, x * s + y * c


def orthogonal(pts):
    out = [pts[0]]
    for p in pts[1:]:
        a = out[-1]
        if a[0] != p[0] and a[1] != p[1]:
            out.append([p[0], a[1]] if abs(p[0] - a[0]) >= abs(p[1] - a[1]) else [a[0], p[1]])
        out.append(p)
    return out


def load(path):
    """Lit un fichier .qet et renvoie (Project, Report)."""
    root = ET.parse(path).getroot()
    if root.tag != "project" and root.tag != "diagram":
        raise ValueError(tr("Ce fichier n'est pas un projet QElectroTech."))
    diagrams = [root] if root.tag == "diagram" else root.findall("diagram")
    if not diagrams:
        raise ValueError(tr("Ce projet QElectroTech ne contient aucun folio."))
    diagrams.sort(key=lambda dg: fnum(dg.get("order"), 0))
    defs = collection_index(root)
    rep = Report()
    p = M.Project()
    p.title = root.get("title") or tr("Projet importé")
    p.folios = []
    syms = p.symbols
    by_uuid = {}   # uuid QET -> (Element, link_type)
    links = []     # (Element, [uuid liés])
    prefixes = {}  # id élément -> préfixe QET (ex. « K »)
    w_avail = M.FOLIO_W - 2 * M.MARGIN - 20
    h_avail = M.FOLIO_H - 2 * M.MARGIN - M.CART_H - 20

    for dg in diagrams:
        f = p.add_folio(plain(dg.get("title", "")) or f"Folio {len(p.folios) + 1}")
        if dg.get("author") and not p.author:
            p.author = dg.get("author")
        rep.folios += 1
        cols, colsize = fnum(dg.get("cols"), 17), fnum(dg.get("colsize"), 60)
        rows, rowsize = fnum(dg.get("rows"), 8), fnum(dg.get("rowsize"), 80)
        # dimensions utiles : cadre QET + tout ce qui dépasse
        xs, ys = [cols * colsize + 25], [rows * rowsize + 25]
        els_xml = dg.find("elements")
        els_xml = list(els_xml) if els_xml is not None else []
        for e in els_xml:
            xs.append(fnum(e.get("x")) + 40)
            ys.append(fnum(e.get("y")) + 40)
        k = min(1.0, w_avail / max(xs), h_avail / max(ys))
        ox, oy = M.MARGIN + 10, M.MARGIN + 10

        def tr(x, y):
            return ox + x * k, oy + y * k

        term = {}  # id de borne QET -> (Element, nom de borne, position QET absolue)
        for e in els_xml:
            tp = e.get("type", "")
            d = defs.get(tp)
            sid, qnames, native = build_symbol(tp, d, k, syms, rep)
            info = element_info(e, syms[sid].get("kind", ""))
            rot = (int(fnum(e.get("orientation"), 0)) % 4) * 90
            ex, ey = tr(fnum(e.get("x")), fnum(e.get("y")))
            el = M.Element(p.new_id(), sid, int(round(ex)), int(round(ey)), rot=rot,
                           tag=clean_tag(info.get("label")),
                           label=info.get("function") or info.get("comment") or info.get("designation") or "",
                           fab=info.get("manufacturer", ""), ref=info.get("manufacturer_reference", ""))
            sk = syms[sid].get("kind")
            # calibres écrits sur l'élément lui-même (ex. repère « Differentiel 63A 300mA »)
            own = ratings_text(" ".join([el.tag, el.label, info.get("comment", ""), info.get("designation", "")]))
            for kk, v in own.items():
                if kk in syms[sid].get("params", {}):
                    el.params[kk] = v
            if sk == "borne":  # « X0.1 » -> bornier X0, borne 1
                m = re.fullmatch(r"(-?[A-Za-z]+\d*)[.:](\w+)", el.tag)
                if m:
                    el.tag, el.params["num"] = m.group(1).lstrip("-"), m.group(2)
            elif sk == "contact" and info.get("marks") and syms[sid].get("role") == "slave":
                el.params["num"] = info["marks"]
            f.elements.append(el)
            rep.elements += 1
            if native:
                rep.simulable += 1
            elif not syms[sid]["t"]:
                rep.decor += 1
            else:
                nm = syms[sid]["name"] or tp.rsplit("/", 1)[-1]
                rep.drawing_only[nm] = rep.drawing_only.get(nm, 0) + 1
            lt = d.get("link_type") if d is not None else None
            prefixes[el.id] = (e.get("prefix") or "").strip()
            if e.get("uuid"):
                by_uuid[e.get("uuid")] = (el, lt or ("" if not native else syms[sid].get("role", "")))
            lu = [x.get("uuid") for x in e.iter("link_uuid") if x.get("uuid")]
            if lu:
                links.append((el, lu))
            # bornes de l'instance -> bornes de la définition (même position locale)
            qt = parse_definition(d)[1] if d is not None else []
            ex0, ey0 = fnum(e.get("x")), fnum(e.get("y"))
            for j, q in enumerate(qt):  # format récent : fil -> (uuid élément, uuid borne)
                if q[4] and e.get("uuid"):
                    rx, ry = rotate(q[0], q[1], rot)
                    term[(e.get("uuid"), q[4])] = (el, qnames[j], (ex0 + rx, ey0 + ry))
            ts = e.find("terminals")
            for t in (ts if ts is not None else []):
                tx, ty = fnum(t.get("x")), fnum(t.get("y"))
                if not qt:
                    continue
                j = min(range(len(qt)), key=lambda jj: math.hypot(qt[jj][0] - tx, qt[jj][1] - ty))
                rx, ry = rotate(tx, ty, rot)
                term[t.get("id")] = (el, qnames[j], (fnum(e.get("x")) + rx, fnum(e.get("y")) + ry))

        for c in (dg.find("conductors") if dg.find("conductors") is not None else []):
            # chaque extrémité : (uuid élément, uuid borne) en format récent, sinon numéro de borne
            a, b = [term.get((c.get(f"element{i}"), c.get(f"terminal{i}"))) if c.get(f"element{i}")
                    else term.get(c.get(f"terminal{i}")) for i in (1, 2)]
            if not a or not b:
                rep.lost += 1
                continue
            pa = next(((x, y) for n, x, y, _d in M.pins(a[0]) if n == a[1]), None)
            pb = next(((x, y) for n, x, y, _d in M.pins(b[0]) if n == b[1]), None)
            if pa is None or pb is None:
                continue
            pts = [list(pa)]
            cx, cy = a[2]
            segs = c.findall("segment")
            for s in segs[:-1]:
                ln = fnum(s.get("length"))
                if s.get("orientation") == "horizontal":
                    cx += ln
                else:
                    cy += ln
                q = tr(cx, cy)
                pts.append([int(round(q[0])), int(round(q[1]))])
            if segs:
                last_h = segs[-1].get("orientation") == "horizontal"
                if len(pts) > 1:  # le dernier segment arrive droit sur la borne
                    if last_h:
                        pts[-1][1] = pb[1]
                    else:
                        pts[-1][0] = pb[0]
                pts.append(list(pb))
                pts = orthogonal(pts)
            else:
                pts = [list(pa)] + M.route(list(pa), list(pb), "v")
            w = M.Wire(p.new_id(), M.normalize_pts(pts), num=plain(c.get("num", "")),
                       section=c.get("conductor_section", ""))
            if len(w.pts) >= 2:
                f.wires.append(w)
                rep.wires += 1

        ins = dg.find("inputs")
        for t in (ins if ins is not None else []):
            s = plain(t.get("text", ""))
            if s:
                x, y = tr(fnum(t.get("x")), fnum(t.get("y")))
                size = 10
                fo = t.get("font", "")
                if "," in fo:
                    size = max(6, int(fnum(fo.split(",")[1], 10) * k))
                f.notes.append(M.Note(p.new_id(), int(round(x)), int(round(y)), s, size))
                rep.notes += 1

    # contacts sans repère : on reprend celui de leur bobine ; renvois liés : même nom
    nrep = 0
    for el, lu in links:
        s = el.symbol()
        others = [by_uuid[u][0] for u in lu if u in by_uuid]
        if s.get("kind") == "link":
            # renvois liés dans QElectroTech : un nom unique par paire (leurs étiquettes, du type
            # « 2-A3 », sont des positions et peuvent se répéter d'une paire à l'autre)
            if not el.params.get("nom"):
                nrep += 1
                nm = f"R{nrep}"
                el.params["nom"] = nm
                for o in others:
                    o.params["nom"] = nm
    link_masters(p, links, by_uuid, prefixes)
    for _fi, el in p.all_elements():
        s = el.symbol()
        if s.get("kind") == "link":
            if not el.params.get("nom"):
                nrep += 1
                # une étiquette du type « 14-B1 » est une position QElectroTech, pas un nom de liaison
                pos = re.fullmatch(r"\d+\s*[-.]\s*[A-Za-z]?\d+[A-Za-z]?", el.tag or "")
                el.params["nom"] = (el.tag if el.tag and not pos else "") or f"R{nrep}"
            el.tag = ""
    if not p.folios:
        p.add_folio("Folio 1")
    infer_voltages(p, rep)
    return p, rep


def link_masters(p, links, by_uuid, prefixes):
    """Relie les contacts à leur bobine comme dans QElectroTech (liens internes, pas le repère).
    Chaque bobine liée reçoit un repère unique ; ses contacts prennent ce repère."""
    def is_slave(el):
        return el.symbol().get("role") == "slave"

    master_of = {}  # id contact -> élément maître
    slaves = {}
    for el, lu in links:
        if el.symbol().get("kind") == "link":
            continue
        partners = [by_uuid[u][0] for u in lu if u in by_uuid]
        if is_slave(el):
            m = next((o for o in partners if not is_slave(o) and o.symbol().get("kind") != "link"), None)
            if m is not None:
                master_of[el.id] = m
                slaves[el.id] = el
        else:
            for o in partners:
                if is_slave(o):
                    master_of.setdefault(o.id, el)
                    slaves[o.id] = o
    if not master_of:
        return
    masters_linked = []
    for m in master_of.values():
        if all(m is not x for x in masters_linked):
            masters_linked.append(m)
    count = {}
    for _fi, e in p.all_elements():
        if e.tag and not is_slave(e):
            count[e.tag] = count.get(e.tag, 0) + 1
    used = set(count)
    for m in masters_linked:
        if m.tag and count.get(m.tag, 0) <= 1:
            continue
        if m.tag:  # même repère sur plusieurs bobines : on les distingue
            k = 2
            while f"{m.tag}.{k}" in used:
                k += 1
            new = f"{m.tag}.{k}"
            count[m.tag] -= 1
        else:
            base = prefixes.get(m.id) or m.symbol().get("prefix") or "K"
            k = 1
            while f"{base}{k}" in used:
                k += 1
            new = f"{base}{k}"
        used.add(new)
        m.tag = new
    for sid, m in master_of.items():
        slaves[sid].tag = m.tag


def volts_in(text):
    m = re.search(r"(\d{2,3})\s*v", (text or "").lower())
    return m.group(1) if m else None


def psu_volts(*texts):
    """Tension de sortie (continue) d'une alimentation : « 24VDC », « 24 V cc »… ; une valeur suivie de AC
    (« 120-240VAC ») est l'entrée secteur et ne compte pas. Par défaut : 24 V."""
    for t in texts:
        m = re.search(r"(\d{1,3})\s*v\s*(dc|cc|=|continu)", (t or "").lower())
        if m:
            return m.group(1)
    for t in texts:
        for m in re.finditer(r"(\d{1,3})\s*v(?!\s*ac)", (t or "").lower()):
            if int(m.group(1)) <= 60:
                return m.group(1)
    return "24"


def infer_voltages(p, rep):
    """Les fichiers QET ne donnent pas la tension des bobines et voyants : on la déduit du circuit.
    Tous les contacts sont supposés fermés, puis on regarde quelle source alimente chaque récepteur."""
    conn = M.Connectivity(p)
    parent = {}

    def find(a):
        while parent.get(a, a) != a:
            a = parent[a]
        return a

    def union(a, b):
        if a is not None and b is not None and find(a) != find(b):
            parent[find(a)] = find(b)

    for _fi, e in p.all_elements():
        s = e.symbol()
        if s and s["kind"] in ("breaker", "rcd", "fuse", "thermal", "switch", "contact", "spdt", "cross"):
            if s["kind"] in ("spdt", "cross") or s.get("contact") == "CO":
                groups = [[t[0] for t in s["t"] if t[0] != "PE"]]
            else:
                groups = s.get("poles", [])  # pôle par pôle : ne jamais relier deux phases entre elles
            for gr in groups:
                ks = [conn.pin_net(e.id, pn) for pn in gr]
                for a, b in zip(ks, ks[1:]):
                    union(a, b)

    def grp(e, pin):
        k = conn.pin_net(e.id, pin)
        return None if k is None else find(k)

    sources = {}  # groupe -> (tension « vue » depuis ce groupe, nom de la source)
    for _fi, e in p.all_elements():
        s = e.symbol()
        if not s:
            continue
        if s["kind"] == "transfo":
            vs = volts_in(e.tag) or volts_in(e.label) or volts_in(s["name"]) or e.param("Vs")
            ph = {pin: grp(e, pin) for pin in ("P1", "P2")}
            e.params["Vs"] = vs
            for pin in ("S1", "S2"):
                g = grp(e, pin)
                if g is not None:
                    sources[g] = (vs, pin)
        elif s["kind"] == "psu":
            vs = psu_volts(e.tag, e.label, s["name"])
            e.params["Vs"] = vs
            for pin in ("+", "-"):
                g = grp(e, pin)
                if g is not None:
                    sources[g] = (vs, pin)
        elif s["kind"] in ("supply3", "supply1"):
            for t in s["t"]:
                g = grp(e, t[0])
                if g is not None:
                    sources.setdefault(g, ("230", t[0]))
    # primaire de transformateur entre deux phases -> 400 V
    for _fi, e in p.all_elements():
        s = e.symbol()
        if s and s["kind"] in ("transfo", "psu"):
            a = sources.get(grp(e, "P1" if s["kind"] == "transfo" else "L"))
            b = sources.get(grp(e, "P2" if s["kind"] == "transfo" else "N"))
            if a and b and a[1] in ("L1", "L2", "L3") and b[1] in ("L1", "L2", "L3") and a[1] != b[1]:
                if s["kind"] == "transfo":
                    e.params["Vp"] = "400"
    changed = 0
    for _fi, e in p.all_elements():
        s = e.symbol()
        if not s or s["kind"] not in ("coil", "lamp", "load") or "V" not in s.get("params", {}):
            continue
        pins_ = [t[0] for t in s["t"] if t[0] != "PE"][:2]
        found = [sources.get(grp(e, pn)) for pn in pins_]
        found = [f for f in found if f]
        v = next((f[0] for f in found if f[1] in ("S1", "S2", "+", "-")), None)
        if v is None and len(found) == 2 and found[0][1] in ("L1", "L2", "L3") and found[1][1] in ("L1", "L2", "L3") \
                and found[0][1] != found[1][1]:
            v = "400"
        own = volts_in(s["name"])
        v = own or v
        if v and str(v) != str(e.param("V")):
            e.params["V"] = str(v)
            changed += 1
    if changed:
        rep.warnings.append(tr("Tension déduite du circuit pour {0} bobine(s)/récepteur(s) "
                            "(modifiable dans les propriétés).").format(changed))
