# -*- coding: utf-8 -*-
"""Vérification statique du schéma (avant ou sans simulation)."""
import model as M
from i18n import tr

PROTECT = ("breaker", "fuse")
SWITCHING = ("breaker", "fuse", "rcd", "thermal", "switch", "contact", "spdt", "cross")
LOADS = ("lamp", "load", "motor1", "motor3", "socket", "coil")
IZ = {"0.75": 6, "1": 10, "1.5": 16, "2.5": 20, "4": 32, "6": 40, "10": 63, "16": 80, "25": 100}


class Err:
    def __init__(self, sev, msg, els=(), wires=(), key=None, fix=None):
        self.sev, self.msg = sev, msg          # sev : "error" / "warning" / "info"
        self.els, self.wires = list(els), list(wires)
        self.key = key or (sev, msg)
        self.fix = fix                         # (texte de la proposition, fonction(project)) ou None

    def __repr__(self):
        return f"[{self.sev}] {self.msg}"


def dtag(e):
    return f"-{e.tag}" if e.tag else tr(e.symbol()["name"])


def all_pins(e):
    s = e.symbol()
    return [t[0] for t in s["t"]] if s else []


def is_rcd(e, s):
    return s["kind"] == "rcd" or (s["kind"] == "breaker" and e.param("IDn"))


class Groups:
    """Regroupe les nœuds électriques reliés par des organes de coupure supposés fermés."""

    def __init__(self, project, conn, open_if):
        self.parent = list(range(conn.nnets))
        for fi, e in project.all_elements():
            s = e.symbol()
            if not s or s["kind"] not in SWITCHING or open_if(e, s):
                continue
            ps = [p for p in all_pins(e)]
            if s["kind"] in ("spdt", "cross") or s.get("contact") == "CO":
                pairs = [(ps[0], q) for q in ps[1:]]
            else:
                pairs = s.get("poles", [])
            for a, b in pairs:
                na, nb = conn.pin_net(e.id, a), conn.pin_net(e.id, b)
                if na is not None and nb is not None:
                    self.union(na, nb)

    def find(self, a):
        while self.parent[a] != a:
            self.parent[a] = self.parent[self.parent[a]]
            a = self.parent[a]
        return a

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[ra] = rb


# ---------------------------------------------------------------- corrections automatiques

def _el(project, eid):
    return project.find_element(eid)[1]


def fix_delete_element(eid):
    def f(project):
        for fo in project.folios:
            fo.elements = [e for e in fo.elements if e.id != eid]
    return f


def fix_separate(fi):
    def f(project):
        if fi < len(project.folios):
            M.separate_all(project, project.folios[fi])
    return f


def fix_delete_wire(wid):
    def f(project):
        for fo in project.folios:
            fo.wires = [w for w in fo.wires if w.id != wid]
    return f


def fix_retag(eid):
    def f(project):
        e = _el(project, eid)
        if e is not None:
            prefix = M.split_tag(e.tag)[0] or "K"
            e.tag = M.next_tag(project, prefix)
    return f


def fix_set_tag(eid, tag):
    def f(project):
        e = _el(project, eid)
        if e is not None:
            e.tag = tag
    return f


def fix_flip_links(ids):
    """Folio suivant <-> folio précédent (même emprise : le miroir est inversé)."""
    def f(project):
        for eid in ids:
            e = _el(project, eid)
            if e is None or not M.link_dir(e):
                continue
            e.sym = "fprec" if M.link_dir(e) == "next" else "fsuiv"
            e.mirror = not e.mirror
    return f


LDIR = {"next": tr("folio suivant"), "prev": tr("folio précédent")}


def link_errors(project):
    errs = []
    for name, g in M.link_groups(project).items():
        nx, pv = g["next"], g["prev"]
        where = lambda t: f"folio {t[0] + 1}"
        if len(nx) + len(pv) == 2 and not (nx and pv):
            d = "next" if nx else "prev"
            a, b = sorted(nx or pv, key=lambda t: (t[0], t[1].x, t[1].y))
            other = b if d == "next" else a
            errs.append(Err("error", tr("Les deux renvois « {0} » ({1}, {2}) sont des renvois "
                                     "{3} : il faut un renvoi folio suivant et un renvoi folio précédent.").format(name, where(a), where(b), LDIR[d]),
                            [a[1].id, b[1].id],
                            fix=(tr("Changer celui du {0} en renvoi "
                                 "{1}").format(where(other), LDIR['prev' if d == 'next' else 'next']), fix_flip_links([other[1].id]))))
            continue
        for d, items in (("next", nx), ("prev", pv)):
            if len(items) > 1:
                errs.append(Err("error", tr("{0} renvois {1} s'appellent « {2} » : un renvoi folio "
                                         "suivant ne se lie qu'à un seul renvoi folio précédent. Renomme-les.").format(len(items), LDIR[d], name),
                                [e.id for _, e in items]))
        if nx and not pv:
            for fi, e in nx:
                errs.append(Err("warning", tr("Renvoi folio suivant « {0} » (folio {1}) : aucun renvoi "
                                           "folio précédent « {2} » ne reprend le circuit.").format(name, fi + 1, name), [e.id]))
        if pv and not nx:
            for fi, e in pv:
                errs.append(Err("warning", tr("Renvoi folio précédent « {0} » (folio {1}) : aucun renvoi "
                                           "folio suivant « {2} » n'amène le circuit.").format(name, fi + 1, name), [e.id]))
        if len(nx) == 1 and len(pv) == 1:
            (fa, a), (fb, b) = nx[0], pv[0]
            if fb < fa:
                errs.append(Err("info", tr("Renvoi « {0} » : le renvoi folio suivant est au folio {1} et "
                                           "le renvoi folio précédent au folio {2}, avant lui.").format(name, fa + 1, fb + 1), [a.id, b.id],
                                fix=(tr("Inverser les deux renvois"), fix_flip_links([a.id, b.id]))))
    return errs


def fix_set_param(eid, key, val):
    def f(project):
        e = _el(project, eid)
        if e is not None:
            e.params[key] = val
    return f


def fix_section(wid, sec):
    def f(project):
        w = project.find_wire(wid)[1]
        if w is not None:
            w.section = sec
    return f


def fix_add_supply(project):
    fo = project.folios[0]
    right = max((M.element_bbox(e)[2] for e in fo.elements), default=0)
    x = M.snap(max(120, right + 120))
    fo.elements.append(M.Element(project.new_id(), "res1", x, M.snap(140), tag=M.next_tag(project, "G")))


# ---- raccordement automatique à la terre

PE_TEXT = (tr("Relier la borne PE de {t} au conducteur de terre le plus proche du folio (fil vert/jaune tracé "
           "automatiquement, sans traverser d'appareil). S'il n'y a pas de terre sur ce folio : ajouter une "
           "prise de terre juste à côté et la relier."))


def _segs(path):
    return list(zip(path, path[1:]))


def _hits_rect(a, b, r):
    x0, x1 = sorted((a[0], b[0]))
    y0, y1 = sorted((a[1], b[1]))
    rx0, ry0, rx1, ry1 = r[0] + 1, r[1] + 1, r[2] - 1, r[3] - 1
    return max(x0, rx0) <= min(x1, rx1) and max(y0, ry0) <= min(y1, ry1)


def _overlap(a, b, c, d):
    """Deux segments orthogonaux colinéaires qui se recouvrent (plus qu'un point)."""
    if a[0] == b[0] == c[0] == d[0]:
        lo, hi = max(min(a[1], b[1]), min(c[1], d[1])), min(max(a[1], b[1]), max(c[1], d[1]))
        return hi > lo
    if a[1] == b[1] == c[1] == d[1]:
        lo, hi = max(min(a[0], b[0]), min(c[0], d[0])), min(max(a[0], b[0]), max(c[0], d[0]))
        return hi > lo
    return False


def _on(pt, a, b):
    return list(pt) in (list(a), list(b)) or M.on_segment(list(pt), list(a), list(b))


def _path_ok(fo, path, own, extra_rects=(), allowed_end=None):
    """Le tracé ne traverse aucun appareil, ne passe sur aucune borne et ne se superpose à aucun fil."""
    start, end = list(path[0]), list(path[-1])
    pins = [(x, y) for e in fo.elements for _, x, y, _ in M.pins(e)]
    rects = [M.element_bbox(e) for e in fo.elements] + list(extra_rects)
    for a, b in _segs(path):
        if a == b:
            continue
        for r in rects:
            if _hits_rect(a, b, r):
                return False
        for q in pins:
            if list(q) in (start, end):
                continue
            if _on(q, a, b):
                return False
        for w in fo.wires:
            for c, d in _segs(w.pts):
                if _overlap(a, b, c, d):
                    return False
    corners = [list(q) for q in path[1:-1]]
    for q in corners:
        for w in fo.wires:
            for c, d in _segs(w.pts):
                if _on(q, c, d):
                    return False
    # le départ ne doit toucher aucun autre fil, l'arrivée seulement le conducteur de terre visé
    for w in fo.wires:
        for c, d in _segs(w.pts):
            if _on(start, c, d):
                return False
    return True


def _pe_nets(project, conn, fi):
    nets = set()
    for e in project.folios[fi].elements:
        s = e.symbol()
        if s and s["kind"] in ("earth", "supply1", "supply3"):
            n = conn.pin_net(e.id, "PE")
            if n is not None:
                nets.add(n)
        if s and s["kind"] == "link" and str(e.param("nom", "")).strip().upper() == "PE":
            n = conn.pin_net(e.id, "1")
            if n is not None:
                nets.add(n)
    for w in project.folios[fi].wires:
        k = conn.wire_keys.get(w.id)
        if k and w.color == "vert/jaune":
            nets.add(conn.net[k[0]])
    # tout le projet : une terre amenée par renvoi depuis un autre folio compte aussi
    for f2, e in project.all_elements():
        s = e.symbol()
        if s and s["kind"] in ("earth", "supply1", "supply3"):
            n = conn.pin_net(e.id, "PE")
            if n is not None:
                nets.add(n)
    return nets


def _add_wire(project, fo, path):
    end = path[-1]
    M.split_wires_at(project, fo, end)
    fo.wires.append(M.Wire(project.new_id(), M.normalize_pts(path), color="vert/jaune"))


def connect_pe(project, eid):
    """Trace un fil vert/jaune de la borne PE de l'appareil vers la terre la plus proche. Renvoie un texte."""
    fi, e = project.find_element(eid)
    if e is None:
        return ""
    fo = project.folios[fi]
    pin = next(((x, y, d) for n, x, y, d in M.pins(e) if n == "PE"), None)
    if pin is None:
        return ""
    P = [pin[0], pin[1]]
    dx, dy = pin[2]
    conn = M.Connectivity(project)
    pe = _pe_nets(project, conn, fi)
    own = conn.pin_key.get((e.id, "PE"))
    targets = []
    for k, n in conn.net.items():
        if k[0] == fi and n in pe and k != own:
            targets.append([k[1], k[2]])
    for w in fo.wires:
        k = conn.wire_keys.get(w.id)
        if not k or conn.net[k[0]] not in pe:
            continue
        for a, b in _segs(w.pts):
            if a[1] == b[1] and min(a[0], b[0]) < P[0] < max(a[0], b[0]):
                targets.append([P[0], a[1]])
            if a[0] == b[0] and min(a[1], b[1]) < P[1] < max(a[1], b[1]):
                targets.append([a[0], P[1]])
    seen, uniq = set(), []
    for t in targets:
        if tuple(t) not in seen:
            seen.add(tuple(t))
            uniq.append(t)
    uniq.sort(key=lambda t: abs(t[0] - P[0]) + abs(t[1] - P[1]))
    for T in uniq[:40]:
        cands = []
        for stub in (0, 20, 40):
            S = [P[0] + dx * stub, P[1] + dy * stub]
            head = [P] if stub == 0 else [P, S]
            for first in ("h", "v"):
                cands.append(head + M.route(S, T, first))
        cands.sort(key=lambda c: (len(M.normalize_pts(c)), sum(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in _segs(c))))
        for path in cands:
            path = M.normalize_pts(path)
            if len(path) >= 2 and _path_ok(fo, path, e):
                _add_wire(project, fo, path)
                return tr("fil de terre tracé")
    # pas de terre accessible : prise de terre à côté
    rot_off = {(0, 1): (0, (0, 20)), (0, -1): (180, (0, -20)), (1, 0): (270, (20, 0)), (-1, 0): (90, (-20, 0))}
    rot, (ox, oy) = rot_off.get((dx, dy), (0, (0, 20)))
    choice = fallback = None
    for dist in (40, 60, 80, 100, 30, 20):
        T = [P[0] + dx * dist, P[1] + dy * dist]
        ea = M.Element(project.new_id(), "terre", T[0] + ox, T[1] + oy, rot=rot)
        bb = M.element_bbox(ea)
        clash = any(_hits_rect((bb[0], bb[1]), (bb[2], bb[3]), M.element_bbox(o)) for o in fo.elements)
        if not clash and _path_ok(fo, [P, T], e, extra_rects=[bb]):
            choice = (ea, T)
            break
        if choice is None and dist == 40:
            fallback = (ea, T)
    ea, T = choice or fallback
    fo.elements.append(ea)
    fo.wires.append(M.Wire(project.new_id(), [P, T], color="vert/jaune"))
    return tr("prise de terre ajoutée")


def fix_connect_pe(eid):
    def f(project):
        connect_pe(project, eid)
    return f


def min_section(In):
    for sec, iz in sorted(IZ.items(), key=lambda kv: float(kv[0])):
        if iz >= In:
            return sec
    return None


def upstream_breaker(project, conn, g, net):
    """Disjoncteur (non différentiel) dont la sortie alimente directement ce nœud."""
    target = g.find(net)
    for fi, e in project.all_elements():
        s = e.symbol()
        if not s or s["kind"] != "breaker" or e.param("IDn"):
            continue
        for a, b in s.get("poles", []):
            nb = conn.pin_net(e.id, b)
            if nb is not None and g.find(nb) == target:
                return e
    return None


def run(project, conn=None):
    conn = conn or M.Connectivity(project)
    errs = []
    els = list(project.all_elements())
    connected = conn.connected_pins()

    supplies = [(fi, e) for fi, e in els if e.symbol() and e.symbol()["kind"] in ("supply3", "supply1")]
    if not supplies:
        errs.append(Err("warning", tr("Aucune alimentation (réseau) dans le projet : rien ne pourra être simulé."),
                        fix=(tr("Ajouter un réseau monophasé 230 V sur le premier folio, à droite du schéma "
                             "(il restera à le câbler)."), fix_add_supply)))

    # appareils qui se chevauchent (seuls les fils ont le droit de se croiser)
    for fi, fo in enumerate(project.folios):
        for a, b in M.overlaps(fo):
            errs.append(Err("error", tr("{0} et {1} se chevauchent (folio {2}) : "
                                     "les appareils ne doivent pas se superposer.").format(dtag(a), dtag(b), fi + 1), [a.id, b.id],
                            key=("overlap", a.id, b.id),
                            fix=(tr("Écarter les appareils qui se chevauchent sur le folio {0} "
                                 "(le plus petit est déplacé vers la place libre la plus proche, ses fils suivent).").format(fi + 1),
                                 fix_separate(fi))))

    # bornes non raccordées
    for fi, e in els:
        s = e.symbol()
        if not s:
            errs.append(Err("error", tr("Symbole inconnu « {0} » (symbole personnel supprimé ?)").format(e.sym), [e.id],
                            fix=(tr("Supprimer cet élément dont le symbole n'existe plus."),
                                 fix_delete_element(e.id))))
            continue
        if s["kind"] in ("custom",) and not s["t"]:
            continue
        free = [p for p in all_pins(e) if (e.id, p) not in connected]
        if not free:
            continue
        if len(free) == len(all_pins(e)):
            errs.append(Err("warning", tr("{0} n'est relié à rien.").format(dtag(e)), [e.id]))
            continue
        if "PE" in free and s["kind"] in ("motor3", "motor1", "load", "socket"):
            errs.append(Err("error", tr("{0} : borne de terre PE non raccordée (masse non protégée).").format(dtag(e)), [e.id],
                            fix=(PE_TEXT.format(t=dtag(e)), fix_connect_pe(e.id))))
            free.remove("PE")
        if free and s["kind"] not in ("res3", "supply3", "supply1"):
            fx = (PE_TEXT.format(t=dtag(e)), fix_connect_pe(e.id)) if free == ["PE"] else None
            errs.append(Err("warning", tr("{0} : borne(s) non raccordée(s) : {1}.").format(dtag(e), ', '.join(free)), [e.id],
                            fix=fx))

    # fils en l'air
    for wid, k in conn.dangling():
        errs.append(Err("warning", tr("Fil en l'air (folio {0}) : une extrémité n'est reliée à rien.").format(k[0] + 1),
                        wires=[wid], fix=(tr("Supprimer ce fil en l'air."), fix_delete_wire(wid))))

    # repères
    seen = {}
    for fi, e in els:
        s = e.symbol()
        if not s or not e.tag or s.get("role") == "slave" or s["kind"] in ("borne", "link"):
            continue
        seen.setdefault(e.tag, []).append(e)
    for tag, lst in seen.items():
        if len(lst) > 1:
            prefix = M.split_tag(tag)[0] or "K"
            ids = [e.id for e in lst[1:]]

            def renum(project, ids=ids):
                for i in ids:
                    fix_retag(i)(project)
            errs.append(Err("error", tr("Repère -{0} utilisé {1} fois.").format(tag, len(lst)), [e.id for e in lst],
                            fix=(tr("Garder -{0} sur le premier et renuméroter les {1} autre(s) "
                                 "avec les repères {2} libres suivants. Les contacts restent sur -{3}.").format(tag, len(ids), prefix, tag),
                                 renum)))
    masters = M.masters(project)
    lonely = [t for t, (fi, m) in masters.items()
              if m.symbol().get("role") == "master" and not M.slaves_of(project, t)]
    for fi, e in els:
        s = e.symbol()
        if s and s.get("role") == "slave" and e.tag not in masters:
            fx = None
            if len(lonely) == 1:
                fx = (tr("Relier ce contact à -{0}, la seule bobine qui ne commande encore aucun contact "
                      "(repère du contact → {1}).").format(lonely[0], lonely[0]), fix_set_tag(e.id, lonely[0]))
            errs.append(Err("error", tr("Contact -{0} : aucune bobine ni relais thermique "
                                     "-{1} ne le commande.").format(e.tag or '?', e.tag or '?'), [e.id], fix=fx))
    for tag, (fi, e) in masters.items():
        if not M.slaves_of(project, tag):
            errs.append(Err("warning", tr("-{0} ne commande aucun contact.").format(tag), [e.id]))

    # renvois de folio (comme QElectroTech : un folio suivant <-> un folio précédent, de même nom)
    errs += link_errors(project)

    # protection contre les surintensités
    phase_nets = set()
    for fi, e in supplies:
        for p in ("L1", "L2", "L3"):
            n = conn.pin_net(e.id, p)
            if n is not None:
                phase_nets.add(n)
    g = Groups(project, conn, lambda e, s: s["kind"] in PROTECT)
    phase_groups = {g.find(n) for n in phase_nets}
    for fi, e in els:
        s = e.symbol()
        if not s or s["kind"] not in LOADS + ("transfo", "psu"):
            continue
        for p in all_pins(e):
            n = conn.pin_net(e.id, p)
            if p != "PE" and n is not None and g.find(n) in phase_groups:
                errs.append(Err("error", tr("{0} n'est protégé par aucun disjoncteur ni fusible.").format(dtag(e)), [e.id]))
                break

    # différentiel 30 mA pour les prises
    g2 = Groups(project, conn, lambda e, s: is_rcd(e, s))
    phase_groups2 = {g2.find(n) for n in phase_nets}
    for fi, e in els:
        s = e.symbol()
        if s and s["kind"] == "socket":
            n = conn.pin_net(e.id, "L")
            if n is not None and g2.find(n) in phase_groups2:
                fx = None
                up = upstream_breaker(project, conn, g, n)
                if up is not None:
                    fx = (tr("Transformer {0} (juste en amont) en disjoncteur différentiel 30 mA.").format(dtag(up)),
                          fix_set_param(up.id, "IDn", "30"))
                errs.append(Err("warning", tr("Prise {0} sans différentiel 30 mA en amont "
                                           "(obligatoire, NF C 15-100).").format(dtag(e)), [e.id], fix=fx))

    # section des fils / calibre de la protection
    g3 = Groups(project, conn, lambda e, s: s["kind"] in PROTECT)
    for fi, e in els:
        s = e.symbol()
        if not s or s["kind"] not in PROTECT:
            continue
        In = e.fparam("In", 0)
        outs = {g3.find(conn.pin_net(e.id, b)) for a, b in s.get("poles", []) if conn.pin_net(e.id, b) is not None}
        for f in project.folios:
            for w in f.wires:
                k = conn.wire_keys.get(w.id)
                if not k or not w.section:
                    continue
                if g3.find(conn.net[k[0]]) in outs and In > IZ.get(str(w.section).replace(",", "."), 999):
                    sec = min_section(In)
                    fx = (tr("Passer ce fil de {0} à {1} mm² (admet {2} A, calibre {3:g} A).").format(w.section, sec, IZ[sec], In),
                          fix_section(w.id, sec)) if sec else None
                    errs.append(Err("error", tr("Fil de {0} mm² protégé par {1} de {2:g} A "
                                             "(maximum {3} A).").format(w.section, dtag(e), In, IZ[str(w.section).replace(',', '.')]),
                                    [e.id], [w.id], fix=fx))
    return errs
