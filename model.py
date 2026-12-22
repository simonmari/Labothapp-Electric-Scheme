# -*- coding: utf-8 -*-
"""Données du projet (folios, éléments, fils), géométrie et connectivité. Aucun Qt ici."""
import copy
import datetime
import json
import math
import re

import symbols as S
from i18n import tr

GRID = 10
FOLIO_W, FOLIO_H = 1190, 842
MARGIN = 20
CART_H = 70
NCOLS, NROWS = 12, 6
FORMAT_VERSION = 1


# ---------------------------------------------------------------- objets

class Element:
    def __init__(self, id, sym, x, y, rot=0, mirror=False, tag="", label="", params=None, fab="", ref=""):
        self.id, self.sym, self.x, self.y = id, sym, x, y
        self.rot, self.mirror = rot % 360, mirror
        self.tag, self.label = tag, label
        self.params = dict(params or {})
        self.fab, self.ref = fab, ref

    def symbol(self):
        return S.get(self.sym)

    def param(self, key, default=None):
        if key in self.params and self.params[key] != "":
            return self.params[key]
        s = self.symbol()
        return s["params"].get(key, default) if s else default

    def fparam(self, key, default=0.0):
        try:
            return float(str(self.param(key, default)).replace(",", "."))
        except (TypeError, ValueError):
            return default

    def to_dict(self):
        return dict(id=self.id, sym=self.sym, x=self.x, y=self.y, rot=self.rot, mirror=self.mirror, tag=self.tag,
                    label=self.label, params=self.params, fab=self.fab, ref=self.ref)

    @classmethod
    def from_dict(cls, d):
        return cls(d["id"], d["sym"], d["x"], d["y"], d.get("rot", 0), d.get("mirror", False), d.get("tag", ""),
                   d.get("label", ""), d.get("params"), d.get("fab", ""), d.get("ref", ""))


class Wire:
    def __init__(self, id, pts, num="", color="", section=""):
        self.id = id
        self.pts = [[int(round(p[0])), int(round(p[1]))] for p in pts]
        self.num, self.color, self.section = num, color, section

    def to_dict(self):
        return dict(id=self.id, pts=self.pts, num=self.num, color=self.color, section=self.section)

    @classmethod
    def from_dict(cls, d):
        return cls(d["id"], d["pts"], d.get("num", ""), d.get("color", ""), d.get("section", ""))


class Note:
    def __init__(self, id, x, y, text, size=10, rot=0):
        self.id, self.x, self.y, self.text, self.size, self.rot = id, x, y, text, size, rot

    def to_dict(self):
        return dict(id=self.id, x=self.x, y=self.y, text=self.text, size=self.size, rot=self.rot)

    @classmethod
    def from_dict(cls, d):
        return cls(d["id"], d["x"], d["y"], d.get("text", ""), d.get("size", 10), d.get("rot", 0))


class Folio:
    def __init__(self, id, title=tr("Nouveau folio"), indice="A", date=""):
        self.id, self.title, self.indice = id, title, indice
        self.date = date or datetime.date.today().strftime("%d/%m/%Y")
        self.elements, self.wires, self.notes = [], [], []

    def to_dict(self):
        return dict(id=self.id, title=self.title, indice=self.indice, date=self.date,
                    elements=[e.to_dict() for e in self.elements], wires=[w.to_dict() for w in self.wires],
                    notes=[n.to_dict() for n in self.notes])

    @classmethod
    def from_dict(cls, d):
        f = cls(d["id"], d.get("title", ""), d.get("indice", "A"), d.get("date", ""))
        f.elements = [Element.from_dict(x) for x in d.get("elements", [])]
        f.wires = [Wire.from_dict(x) for x in d.get("wires", [])]
        f.notes = [Note.from_dict(x) for x in d.get("notes", [])]
        return f


class Project:
    def __init__(self):
        self.title, self.author, self.company = tr("Nouveau projet"), "", ""
        self.next_id = 1
        self.folios = []
        self.symbols = {}  # symboles propres au projet (ex. importés de QElectroTech)
        self.add_folio(tr("Schéma de puissance"))

    def new_id(self):
        self.next_id += 1
        return self.next_id

    def add_folio(self, title=tr("Nouveau folio"), index=None):
        f = Folio(self.new_id(), title)
        if index is None:
            self.folios.append(f)
        else:
            self.folios.insert(index, f)
        return f

    def all_elements(self):
        for fi, f in enumerate(self.folios):
            for e in f.elements:
                yield fi, e

    def find_element(self, eid):
        for fi, f in enumerate(self.folios):
            for e in f.elements:
                if e.id == eid:
                    return fi, e
        return None, None

    def find_wire(self, wid):
        for fi, f in enumerate(self.folios):
            for w in f.wires:
                if w.id == wid:
                    return fi, w
        return None, None

    def to_dict(self):
        return dict(format="editeur-elec", version=FORMAT_VERSION, title=self.title, author=self.author,
                    company=self.company, next_id=self.next_id, folios=[f.to_dict() for f in self.folios],
                    symbols=self.symbols)

    @classmethod
    def from_dict(cls, d):
        p = cls()
        p.title, p.author, p.company = d.get("title", ""), d.get("author", ""), d.get("company", "")
        p.symbols = d.get("symbols") or {}
        for sid, sym in p.symbols.items():
            S.SYMBOLS[sid] = sym
        p.folios = [Folio.from_dict(x) for x in d.get("folios", [])] or [Folio(2, "Folio 1")]
        ids = [p.next_id, d.get("next_id", 1)]
        for f in p.folios:
            ids.append(f.id)
            ids += [o.id for o in f.elements + f.wires + f.notes]
        p.next_id = max(ids) + 1
        migrate_links(p)
        return p

    def dumps(self):
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=1)

    @classmethod
    def loads(cls, text):
        d = json.loads(text)
        if d.get("format") != "editeur-elec":
            raise ValueError(tr("Ce fichier n'est pas un projet Labothapp Electric Scheme."))
        return cls.from_dict(d)


# ---------------------------------------------------------------- géométrie

def snap(v):
    return int(round(v / GRID)) * GRID


def transform(el, x, y):
    """Coordonnées locales du symbole -> coordonnées de la page."""
    if el.mirror:
        x = -x
    a = math.radians(el.rot)
    c, s = round(math.cos(a)), round(math.sin(a))
    return el.x + x * c - y * s, el.y + x * s + y * c


def pin_dir(el, d):
    vec = {"N": (0, -1), "S": (0, 1), "E": (1, 0), "W": (-1, 0)}[d]
    x, y = transform(el, *vec)
    return (round(x - el.x), round(y - el.y))


def pins(el):
    """[(nom, x, y, direction)] en coordonnées de la page."""
    s = el.symbol()
    if not s:
        return []
    out = []
    for name, x, y, d in s["t"]:
        px, py = transform(el, x, y)
        out.append((name, int(round(px)), int(round(py)), pin_dir(el, d)))
    return out


def element_bbox(el):
    s = el.symbol()
    x0, y0, x1, y1 = S.bbox(s) if s else (-10, -10, 10, 10)
    pts = [transform(el, x, y) for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1))]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


# ---------------------------------------------------------------- non-chevauchement des appareils
# Deux appareils (éléments qui ont des bornes) ne peuvent jamais se chevaucher : seuls les fils se croisent.
# Les dessins sans borne (cadres, rails, étiquettes importés de QET) ne comptent pas.

def is_material(el):
    s = el.symbol()
    return bool(s and s["t"])


def _boxes_overlap(a, b):
    # se toucher (borne contre borne) est permis : il faut une vraie surface commune
    return a[0] < b[2] - 1 and b[0] < a[2] - 1 and a[1] < b[3] - 1 and b[1] < a[3] - 1


def overlaps(folio, ids=None):
    """Paires (a, b) d'appareils qui se chevauchent ; avec ids, seulement celles qui touchent l'un de ces id."""
    mats = [(e, element_bbox(e)) for e in folio.elements if is_material(e)]
    out = []
    for i, (a, ra) in enumerate(mats):
        for b, rb in mats[i + 1:]:
            if ids is not None and a.id not in ids and b.id not in ids:
                continue
            if _boxes_overlap(ra, rb):
                out.append((a, b))
    return out


def group_overlaps(folio, els, dx=0, dy=0):
    """Nombre de chevauchements entre le groupe els (décalé de dx, dy) et les autres appareils du folio."""
    ids = {e.id for e in els}
    mine = [element_bbox(e) for e in els if is_material(e)]
    mine = [(r[0] + dx, r[1] + dy, r[2] + dx, r[3] + dy) for r in mine]
    n = 0
    for o in folio.elements:
        if o.id in ids or not is_material(o):
            continue
        r = element_bbox(o)
        n += sum(1 for m in mine if _boxes_overlap(m, r))
    return n


def _in_page(r):
    return r[0] >= MARGIN + 12 and r[1] >= MARGIN + 12 and r[2] <= FOLIO_W - MARGIN and r[3] <= FOLIO_H - MARGIN - CART_H


def free_offset(folio, els, max_dist=600):
    """Plus petit décalage (dx, dy) sur la grille qui pose le groupe els sans chevaucher d'autre appareil
    (et sans sortir du cadre s'il y était). (0, 0) si la place est déjà libre, None si rien trouvé."""
    mats = [e for e in els if is_material(e)]
    if not mats:
        return (0, 0)
    ids = {e.id for e in els}
    mine = [element_bbox(e) for e in mats]
    others = [element_bbox(o) for o in folio.elements if o.id not in ids and is_material(o)]
    keep_in = all(_in_page(r) for r in mine)

    def ok(dx, dy):
        for m in mine:
            m = (m[0] + dx, m[1] + dy, m[2] + dx, m[3] + dy)
            if keep_in and not _in_page(m):
                return False
            if any(_boxes_overlap(m, r) for r in others):
                return False
        return True

    for ring in range(0, max_dist // GRID + 1):
        cands = [(i, j) for i in range(-ring, ring + 1) for j in range(-ring, ring + 1) if max(abs(i), abs(j)) == ring]
        cands.sort(key=lambda c: (c[0] ** 2 + c[1] ** 2, abs(c[1]), c))
        for i, j in cands:
            if ok(i * GRID, j * GRID):
                return (i * GRID, j * GRID)
    return None


def adjust_end(orig, which, nx, ny):
    """Déplace une extrémité d'un fil en gardant des segments horizontaux / verticaux."""
    pts = [list(q) for q in orig]
    if which == "b":
        pts.reverse()
    p0, new = pts[0], [nx, ny]
    if len(pts) == 2:
        q = pts[1]
        if p0[0] == q[0] and new[0] != q[0]:
            my = snap((new[1] + q[1]) / 2)
            pts = [new, [new[0], my], [q[0], my], q]
        elif p0[1] == q[1] and new[1] != q[1]:
            mx = snap((new[0] + q[0]) / 2)
            pts = [new, [mx, new[1]], [mx, q[1]], q]
        else:
            pts = [new, q]
    else:
        q = pts[1]
        if p0[0] == q[0]:
            q = [new[0], q[1]]
        elif p0[1] == q[1]:
            q = [q[0], new[1]]
        pts = [new, q] + pts[2:]
    if which == "b":
        pts.reverse()
    return pts


def move_element(project, folio, el, dx, dy):
    """Déplace un élément sans rien débrancher : les fils qui n'arrivent qu'à lui suivent ; là où sa borne
    était partagée (autre appareil au même point, fil qui passe dessus), un fil de liaison est ajouté."""
    old = pins(el)
    shared = set()
    for _, x, y, _ in old:
        pt = [x, y]
        if any((xx, yy) == (x, y) for o in folio.elements if o is not el for _, xx, yy, _ in pins(o)):
            shared.add((x, y))
        elif any(pt not in (w.pts[0], w.pts[-1]) and
                 (pt in w.pts[1:-1] or any(on_segment(pt, a, b) for a, b in zip(w.pts, w.pts[1:])))
                 for w in folio.wires):
            shared.add((x, y))
    free_ends = {(x, y) for _, x, y, _ in old} - shared
    el.x += dx
    el.y += dy
    for w in folio.wires:
        a, b = tuple(w.pts[0]) in free_ends, tuple(w.pts[-1]) in free_ends
        if a and b:
            w.pts = [[q[0] + dx, q[1] + dy] for q in w.pts]
        elif a:
            w.pts = normalize_pts(adjust_end(w.pts, "a", w.pts[0][0] + dx, w.pts[0][1] + dy))
        elif b:
            w.pts = normalize_pts(adjust_end(w.pts, "b", w.pts[-1][0] + dx, w.pts[-1][1] + dy))
    for (_, x, y, _), (_, nx, ny, _) in zip(old, pins(el)):
        if (x, y) in shared:
            w = Wire(project.new_id(), normalize_pts([[x, y]] + route([x, y], [nx, ny], "h")))
            folio.wires.append(w)
            split_wires_at(project, folio, [x, y], exclude=w)


def separate_all(project, folio):
    """Écarte les appareils qui se chevauchent (le moins de déplacement possible). Renvoie le nombre déplacé."""
    moved = 0
    for _ in range(2 * len(folio.elements)):
        pairs = overlaps(folio)
        if not pairs:
            break
        a, b = pairs[0]
        # on déplace le plus petit des deux
        ra, rb = element_bbox(a), element_bbox(b)
        el = b if (rb[2] - rb[0]) * (rb[3] - rb[1]) <= (ra[2] - ra[0]) * (ra[3] - ra[1]) else a
        d = free_offset(folio, [el], max_dist=1200)
        if not d or d == (0, 0):
            break
        move_element(project, folio, el, *d)
        moved += 1
    return moved


def location(project, fi, x, y):
    """Repère de position « folio-colonneLigne », ex. 2-5C."""
    cw = (FOLIO_W - 2 * MARGIN) / NCOLS
    rh = (FOLIO_H - 2 * MARGIN - CART_H) / NROWS
    col = min(NCOLS, max(1, int((x - MARGIN) // cw) + 1))
    row = min(NROWS, max(1, int((y - MARGIN) // rh) + 1))
    return f"{fi + 1}-{col}{chr(64 + row)}"


# ---------------------------------------------------------------- renvois de folio (comme QElectroTech)

def link_dir(el):
    """« next » (folio suivant), « prev » (folio précédent) ou None (pas un renvoi)."""
    s = el.symbol()
    if not s or s.get("kind") != "link":
        return None
    return s.get("link") or "next"


def link_name(el):
    return str(el.param("nom", "")).strip().upper()


def link_groups(project):
    """{nom: {"next": [(fi, el)], "prev": [(fi, el)]}} pour tous les renvois du projet."""
    out = {}
    for fi, e in project.all_elements():
        d = link_dir(e)
        if d:
            out.setdefault(link_name(e), {"next": [], "prev": []})[d].append((fi, e))
    return out


def link_partners(project, el, groups=None):
    """Renvois liés à el : ceux de même nom et de sens opposé."""
    d = link_dir(el)
    if not d:
        return []
    g = (groups or link_groups(project)).get(link_name(el), {})
    return g.get("prev" if d == "next" else "next", [])


def free_link_names(project, want):
    """Noms des renvois de sens opposé à `want` qui attendent encore leur partenaire
    (pour un nouveau « folio précédent » : les « folio suivant » sans folio précédent, et inversement)."""
    other = "prev" if want == "next" else "next"
    return [n for n, g in link_groups(project).items() if g[other] and not g[want]]


def new_link_name(project):
    used = set(link_groups(project))
    for i in range(26 * 20):
        n = chr(65 + i % 26) + (str(i // 26) if i >= 26 else "")
        if n not in used:
            return n
    return f"R{len(used) + 1}"


def migrate_links(project):
    """Anciens renvois sans sens -> folio suivant / folio précédent. Dans chaque paire, le renvoi du premier
    folio devient le « folio suivant ». Le dessin garde la même emprise (le précédent est mis en miroir)."""
    old = {}
    for fi, e in project.all_elements():
        if e.sym == "renvoi":
            old.setdefault(link_name(e), []).append((fi, e))
    for items in old.values():
        items.sort(key=lambda t: (t[0], t[1].x, t[1].y))
        for i, (fi, e) in enumerate(items):
            if i == 0:
                e.sym = "fsuiv"
            else:
                e.sym = "fprec"
                e.mirror = not e.mirror
    return sum(len(v) for v in old.values())


def on_segment(p, a, b):
    """p strictement à l'intérieur du segment orthogonal [a, b] (extrémités exclues)."""
    if a[0] == b[0] == p[0]:
        return min(a[1], b[1]) < p[1] < max(a[1], b[1])
    if a[1] == b[1] == p[1]:
        return min(a[0], b[0]) < p[0] < max(a[0], b[0])
    if a != b and (p != a and p != b):  # segment oblique (rare)
        cross = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        if cross == 0:
            return min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])
    return False


def normalize_pts(pts):
    """Retire les points doublons et les points intermédiaires alignés."""
    out = []
    for p in pts:
        p = [int(round(p[0])), int(round(p[1]))]
        if not out or out[-1] != p:
            out.append(p)
    changed = True
    while changed and len(out) > 2:
        changed = False
        for i in range(1, len(out) - 1):
            a, b, c = out[i - 1], out[i], out[i + 1]
            if (a[0] == b[0] == c[0]) or (a[1] == b[1] == c[1]):
                # aligné : ne supprime que si b est entre a et c (pas de retour arrière)
                del out[i]
                changed = True
                break
    return out


def route(a, b, first="h"):
    """Chemin orthogonal en L de a vers b."""
    if a[0] == b[0] or a[1] == b[1]:
        return [list(b)]
    if first == "h":
        return [[b[0], a[1]], list(b)]
    return [[a[0], b[1]], list(b)]


def split_wires_at(project, folio, pt, exclude=None):
    """Coupe en deux tout fil dont le milieu passe par pt (création d'une jonction)."""
    pt = list(pt)
    for w in list(folio.wires):
        if w is exclude:
            continue
        for i in range(len(w.pts) - 1):
            a, b = w.pts[i], w.pts[i + 1]
            inner_vertex = 0 < i and w.pts[i] == pt
            if on_segment(pt, a, b) or inner_vertex:
                if inner_vertex:
                    first, second = w.pts[:i + 1], w.pts[i:]
                else:
                    first, second = w.pts[:i + 1] + [pt], [pt] + w.pts[i + 1:]
                w.pts = normalize_pts(first)
                nw = Wire(project.new_id(), normalize_pts(second), w.num, w.color, w.section)
                folio.wires.insert(folio.wires.index(w) + 1, nw)
                break


def clean_wires(folio):
    for w in list(folio.wires):
        w.pts = normalize_pts(w.pts)
        if len(w.pts) < 2:
            folio.wires.remove(w)


# ---------------------------------------------------------------- repères

def split_tag(tag):
    m = re.match(r"^([A-Za-z]*)(\d*)$", tag or "")
    return (m.group(1), int(m.group(2)) if m.group(2) else 0) if m else (tag, 0)


def next_tag(project, prefix):
    n = 0
    for _, e in project.all_elements():
        p, k = split_tag(e.tag)
        if p == prefix:
            n = max(n, k)
    return f"{prefix}{n + 1}"


def masters(project):
    """{repère: (folio, élément)} des bobines et relais thermiques."""
    out = {}
    for fi, e in project.all_elements():
        s = e.symbol()
        if s and s.get("role") == "master" and e.tag:
            out.setdefault(e.tag, (fi, e))
    # contacts auxiliaires d'un disjoncteur ou d'un interrupteur (fréquent dans les fichiers importés)
    slave_tags = {e.tag for _fi, e in project.all_elements()
                  if e.tag and e.symbol() and e.symbol().get("role") == "slave"}
    for fi, e in project.all_elements():
        s = e.symbol()
        if s and e.tag in slave_tags and e.tag not in out and s["kind"] in ("breaker", "rcd", "fuse", "switch"):
            out[e.tag] = (fi, e)
    return out


def slaves_of(project, tag):
    out = []
    for fi, e in project.all_elements():
        s = e.symbol()
        if s and s.get("role") == "slave" and e.tag == tag:
            out.append((fi, e))
    return out


# ---------------------------------------------------------------- connectivité

class Connectivity:
    """Points de connexion, nœuds électriques (« nets ») et graphe des fils."""

    def __init__(self, project):
        self.project = project
        self.parent = {}
        self.pin_key = {}        # (el_id, pin) -> clé de point
        self.key_pins = {}       # clé -> [(el_id, pin)]
        self.key_wires = {}      # clé -> [wire_id] (extrémités)
        self.edges = []          # (type, id, clé_a, clé_b)  type : wire / link
        self.wire_keys = {}      # wire_id -> (clé_a, clé_b)
        for fi, f in enumerate(project.folios):
            for e in f.elements:
                for name, x, y, _ in pins(e):
                    k = (fi, x, y)
                    self.pin_key[(e.id, name)] = k
                    self.key_pins.setdefault(k, []).append((e.id, name))
                    self._add(k)
            for w in f.wires:
                if len(w.pts) < 2:
                    continue
                ka, kb = (fi, *w.pts[0]), (fi, *w.pts[-1])
                ka, kb = tuple(ka), tuple(kb)
                self._add(ka); self._add(kb)
                self.key_wires.setdefault(ka, []).append(w.id)
                self.key_wires.setdefault(kb, []).append(w.id)
                self.edges.append(("wire", w.id, ka, kb))
                self.wire_keys[w.id] = (ka, kb)
                self.union(ka, kb)
        # liaisons internes : bornes (traversantes) et renvois de même nom
        links = {}
        for fi, e in project.all_elements():
            s = e.symbol()
            if not s:
                continue
            if s["kind"] == "borne":  # toutes les bornes d'un même élément borne sont reliées
                ks = [self.pin_key.get((e.id, t[0])) for t in s["t"]]
                ks = [k for k in ks if k]
                for a, b in zip(ks, ks[1:]):
                    self.edges.append(("link", e.id, a, b))
                    self.union(a, b)
            for grp in s.get("bridges", []):  # bornes reliées à l'intérieur de l'appareil (ex. deux « + »)
                ks = [self.pin_key.get((e.id, pn)) for pn in grp]
                ks = [k for k in ks if k]
                for a, b in zip(ks, ks[1:]):
                    self.edges.append(("link", e.id, a, b))
                    self.union(a, b)
            if s["kind"] == "link":
                k = self.pin_key.get((e.id, s["t"][0][0])) if s["t"] else None
                if k:
                    links.setdefault(link_name(e), []).append((e.id, k, link_dir(e)))
        self.link_groups = links
        # un folio suivant est relié au(x) folio(s) précédent(s) de même nom
        for name, items in links.items():
            nx = [(i, k) for i, k, d in items if d == "next"]
            pv = [(i, k) for i, k, d in items if d == "prev"]
            for ida, ka in nx:
                for idb, kb in pv:
                    self.edges.append(("link", ida, ka, kb))
                    self.union(ka, kb)
        roots = {}
        self.net = {}
        for k in self.parent:
            r = self.find(k)
            self.net[k] = roots.setdefault(r, len(roots))
        self.nnets = len(roots)

    def _add(self, k):
        self.parent.setdefault(k, k)

    def find(self, k):
        while self.parent[k] != k:
            self.parent[k] = self.parent[self.parent[k]]
            k = self.parent[k]
        return k

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[ra] = rb

    def pin_net(self, el_id, pin):
        k = self.pin_key.get((el_id, pin))
        return self.net.get(k) if k else None

    def connected_pins(self):
        """Ensemble des (el_id, pin) reliés à autre chose."""
        out = set()
        for k, plist in self.key_pins.items():
            if len(plist) > 1 or self.key_wires.get(k):
                out.update(plist)
        for (t, eid, ka, kb) in self.edges:
            if t == "link":
                for k in (ka, kb):
                    out.update(self.key_pins.get(k, []))
        return out

    def junctions(self, fi):
        """Points où au moins 3 conducteurs se rejoignent (point de jonction dessiné)."""
        out = []
        for k, wl in self.key_wires.items():
            if k[0] == fi and len(wl) + len(self.key_pins.get(k, [])) >= 3 and len(wl) >= 2:
                out.append((k[1], k[2]))
        return out

    def dangling(self):
        """Extrémités de fils reliées à rien : [(wire_id, clé)]."""
        out = []
        for k, wl in self.key_wires.items():
            if len(wl) == 1 and not self.key_pins.get(k):
                out.append((wl[0], k))
        return out


def phase_nets(project, conn):
    """Potentiels identifiés hors simulation : {net: "L1"|"L2"|"L3"|"N"}.
    Les pôles des appareils 3P+N donnent leur phase aux fils raccordés ; elle se propage au travers
    des autres appareils à pôles (disjoncteur, contacts, sectionneur, fusible...) pôle par pôle."""
    labels = {}
    for fi, e in project.all_elements():
        s = e.symbol()
        if s and s.get("poles") and len(s["poles"]) == 4 and s.get("kind") in ("breaker", "rcd", "switch", "contact"):
            for lab, (a, b) in zip(S.PHASE_LABELS_4P, s["poles"]):
                for pin in (a, b):
                    n = conn.pin_net(e.id, pin)
                    if n is not None:
                        labels.setdefault(n, lab)
    changed = True
    while changed:
        changed = False
        for fi, e in project.all_elements():
            s = e.symbol()
            if not s or s.get("kind") in ("spdt", "cross") or s.get("contact") == "CO":
                continue
            for a, b in s.get("poles", []):
                na, nb = conn.pin_net(e.id, a), conn.pin_net(e.id, b)
                if na is None or nb is None:
                    continue
                if na in labels and nb not in labels:
                    labels[nb] = labels[na]; changed = True
                elif nb in labels and na not in labels:
                    labels[na] = labels[nb]; changed = True
    return labels


def auto_number(project):
    """Numérotation automatique des fils : un numéro par potentiel (L1, N, PE pour le réseau)."""
    conn = Connectivity(project)
    names = {}
    for fi, e in project.all_elements():
        s = e.symbol()
        if s and s["kind"] in ("supply3", "supply1"):
            for name, *_ in pins(e):
                n = conn.pin_net(e.id, name)
                if n is not None:
                    names.setdefault(n, "L" if (name == "L1" and s["kind"] == "supply1") else name)
    counter = 0
    for fi, f in enumerate(project.folios):
        for w in sorted(f.wires, key=lambda w: (min(p[0] for p in w.pts), min(p[1] for p in w.pts))):
            k = conn.wire_keys.get(w.id)
            if not k:
                continue
            n = conn.net[k[0]]
            if n not in names:
                counter += 1
                names[n] = str(counter)
            w.num = names[n]
    return counter


def clone(obj):
    return copy.deepcopy(obj)
