# -*- coding: utf-8 -*-
"""Nomenclature (liste du matériel) et plan de bornes, avec export CSV."""
import csv
import re
from collections import OrderedDict, defaultdict

import model as M
from i18n import tr

SKIP = ("contact", "link", "earth")


def caracteristiques(e):
    s = e.symbol()
    k = s["kind"]
    p = e.param
    if k == "breaker":
        txt = tr("{0} A courbe {1}").format(p('In'), p('courbe'))
        return txt + (tr(", {0} mA").format(p('IDn')) if p("IDn") else "")
    if k == "rcd":
        return tr("{0} A, {1} mA").format(p('In'), p('IDn'))
    if k == "fuse":
        return f"{p('In')} A"
    if k == "thermal":
        return tr("réglage {0} A").format(p('Ir'))
    if k == "coil":
        return tr("bobine {0} V").format(p('V')) + (f", {p('t')} s" if s.get("mode") in ("ton", "toff", "stair") else "")
    if k in ("lamp", "load", "motor1", "motor3"):
        txt = f"{p('V')} V, {p('P')} W"
        return txt + (f", {p('couleur')}" if p("couleur") else "")
    if k == "transfo":
        return tr("{0} V / {1} V, {2} VA").format(p('Vp'), p('Vs'), p('P'))
    if k == "psu":
        return f"230 V~ / {p('Vs')} V=, {p('P')} W"
    if k == "socket":
        return f"{p('In')} A"
    return ""


def bom_detail(project):
    rows = []
    for fi, e in project.all_elements():
        s = e.symbol()
        if not s or s["kind"] in SKIP:
            continue
        tag = f"-{e.tag}" + (f":{e.param('num')}" if s["kind"] == "borne" and e.param("num") else "") if e.tag else ""
        rows.append([tag, tr(s["name"]), caracteristiques(e), e.label, M.location(project, fi, e.x, e.y), e.fab, e.ref])
    def nat(t):
        m = re.match(r"^-?([A-Za-z]*)(\d*)(.*)$", t)
        return (t == "", m.group(1), int(m.group(2) or 0), m.group(3)) if m else (True, t, 0, "")
    rows.sort(key=lambda r: nat(r[0]))
    return [tr("Repère"), tr("Désignation"), tr("Caractéristiques"), tr("Fonction"), tr("Position"), tr("Fabricant"), tr("Référence")], rows


def bom_grouped(project):
    groups = OrderedDict()
    for fi, e in project.all_elements():
        s = e.symbol()
        if not s or s["kind"] in SKIP:
            continue
        key = (tr(s["name"]), caracteristiques(e), e.fab, e.ref)
        groups.setdefault(key, []).append(f"-{e.tag}" if e.tag else "")
    rows = []
    for (name, car, fab, ref), tags in groups.items():
        rows.append([str(len(tags)), name, car, fab, ref, ", ".join(sorted(set(t for t in tags if t)))])
    rows.sort(key=lambda r: r[1])
    return [tr("Quantité"), tr("Désignation"), tr("Caractéristiques"), tr("Fabricant"), tr("Référence"), tr("Repères")], rows


def terminal_plan(project):
    conn = M.Connectivity(project)
    # graphe sans les liaisons internes des bornes
    adj = defaultdict(list)
    for t, eid, ka, kb in conn.edges:
        if t == "wire" or project.find_element(eid)[1] is None or project.find_element(eid)[1].symbol()["kind"] == "link":
            adj[ka].append(kb)
            adj[kb].append(ka)
    wire_num = {}
    for f in project.folios:
        for w in f.wires:
            if w.num and w.id in conn.wire_keys:
                for k in conn.wire_keys[w.id]:
                    wire_num.setdefault(k, w.num)

    def reached(eid, pin):
        start = conn.pin_key.get((eid, pin))
        if not start:
            return "", ""
        seen, stack, found, nums = {start}, [start], [], set()
        while stack:
            k = stack.pop()
            if k in wire_num:
                nums.add(wire_num[k])
            for oid, opin in conn.key_pins.get(k, []):
                if oid != eid:
                    oe = project.find_element(oid)[1]
                    if oe and oe.tag:
                        found.append(f"-{oe.tag}:{opin}" if oe.symbol()["kind"] != "borne" else f"-{oe.tag}:{oe.param('num')}")
            for nb in adj[k]:
                if nb not in seen:
                    seen.add(nb)
                    stack.append(nb)
        return ", ".join(sorted(set(found))), ", ".join(sorted(nums))

    rows = []
    for fi, e in project.all_elements():
        s = e.symbol()
        if s and s["kind"] == "borne":
            up, n1 = reached(e.id, "a")
            down, n2 = reached(e.id, "b")
            rows.append([f"-{e.tag}", str(e.param("num")), M.location(project, fi, e.x, e.y), up, down,
                         n1 or n2])

    def keyf(r):
        try:
            return (r[0], int(r[1]))
        except ValueError:
            return (r[0], 10 ** 6)
    rows.sort(key=keyf)
    return [tr("Bornier"), tr("Borne"), tr("Position"), tr("Côté haut (relié à)"), tr("Côté bas (relié à)"), tr("Fil n°")], rows


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:  # BOM : Excel ouvre les accents correctement
        w = csv.writer(f, delimiter=";")
        w.writerow(header)
        w.writerows(rows)
