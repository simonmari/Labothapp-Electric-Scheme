# -*- coding: utf-8 -*-
"""Moteur de simulation : calcul en régime alternatif (phaseurs), protections, relais, temporisations.

Chaque nœud électrique reçoit une tension complexe ; les récepteurs sont des admittances, les
contacts fermés des résistances de 1 mΩ, le réseau une source de 230 V (50 mΩ interne).
Les défauts (court-circuit, surcharge, fuite à la terre…) apparaissent donc naturellement.
"""
import cmath
import math
from collections import defaultdict

import numpy as np

import model as M
from checks import Err, dtag
from i18n import tr

A3 = cmath.exp(-2j * math.pi / 3)
PHASES = {"L1": 230 + 0j, "L2": 230 * A3, "L3": 230 * A3 * A3}
REFS = [230 + 0j, 230 * A3, 230 * A3 * A3, 1 + 0j]
G_SW = 1000.0      # contact fermé : 1 mΩ
G_SRC = 20.0       # impédance interne du réseau : 50 mΩ
G_EARTH = 0.1      # prise de terre : 10 Ω
G_LEAK = 1e-7      # fuite de chaque nœud vers la terre (évite les nœuds flottants)
CURVE = {"B": 5, "C": 10, "D": 20}
SUPPLY_LIMIT = 1000.0   # A : le disjoncteur de branchement du réseau saute au-delà
HEAT_TRIP = 3.0


# appareils qui relient galvaniquement leurs bornes (pour savoir si un fil est en continu ou en alternatif)
DC_PASS = ("psu", "transfo", "breaker", "rcd", "fuse", "thermal", "switch", "contact", "spdt", "cross",
           "coil", "lamp", "load", "borne")


class Simulator:
    def __init__(self, project):
        self.p = project
        self.conn = M.Connectivity(project)
        self.items = []
        for fi, e in project.all_elements():
            s = e.symbol()
            if s and s.get("kind"):
                self.items.append((fi, e, s))
        self.byid = {e.id: (fi, e, s) for fi, e, s in self.items}
        self.masters = M.masters(project)
        self.st = {e.id: self._init_state(s) for fi, e, s in self.items}
        self.time = 0.0
        self.events = []           # erreurs mémorisées (déclenchements, destructions)
        self.live = []             # erreurs de l'instant
        self.fault_wires = {}      # fil -> élément qui a déclenché
        self.wire_info, self.el_info = {}, {}
        self.version = 0           # change quand la liste des erreurs change
        self.update(0.0)

    # ------------------------------------------------------------ états
    @staticmethod
    def _init_state(s):
        k = s["kind"]
        if k in ("breaker", "rcd", "fuse"):
            return {"on": True, "tripped": False, "heat": 0.0}
        if k == "thermal":
            return {"tripped": False, "heat": 0.0, "I": 0.0}
        if k == "switch":
            return {"pressed": False}
        if k in ("spdt", "cross"):
            return {"pos": False}
        if k == "coil":
            return {"en": False, "out": False, "t0": None, "t1": None, "burned": False, "flips": 0, "forced": False}
        if k in ("supply3", "supply1"):
            return {"blown": False}
        if k in ("transfo", "psu"):
            return {"vs": 0j, "pl": 0.0}
        if k == "socket":
            return {"plugged": False}
        if k == "motor3":
            return {"stalled": False, "burned": False}
        return {"burned": False}

    def master_out(self, tag):
        m = self.masters.get(tag)
        if not m:
            return False
        st = self.st.get(m[1].id, {})
        k = m[1].symbol()["kind"]
        if k == "thermal":
            return bool(st.get("tripped"))
        if k in ("breaker", "rcd", "fuse"):
            return bool(st.get("on")) and not st.get("tripped")
        if k == "switch":
            return bool(self.closures(m[1], m[1].symbol()))
        return bool(st.get("out"))

    def closures(self, e, s):
        """Paires de bornes reliées (contact fermé) dans l'état actuel."""
        k, st = s["kind"], self.st[e.id]
        poles = [tuple(p) for p in s.get("poles", [])]
        if k in ("breaker", "rcd", "fuse"):
            return poles if st["on"] and not st["tripped"] else []
        if k == "thermal":
            return poles
        if k == "switch":
            closed = st["pressed"] if s.get("contact", "NO") == "NO" else not st["pressed"]
            return poles if closed else []
        if k == "contact":
            out = self.master_out(e.tag)
            if s.get("contact") == "CO":
                ps = [t[0] for t in s["t"]]  # commun, NO, NF
                return [(ps[0], ps[1])] if out else [(ps[0], ps[2])]
            closed = out if s.get("contact", "NO") == "NO" else not out
            return poles if closed else []
        if k == "spdt":
            return [("C", "2")] if st["pos"] else [("C", "1")]
        if k == "cross":
            return [("1", "4"), ("2", "3")] if st["pos"] else [("1", "3"), ("2", "4")]
        return []

    def draw_states(self, eid):
        fi, e, s = self.byid.get(eid, (None, None, None))
        if not s:
            return set()
        k = s["kind"]
        st = self.st[eid]
        if k in ("spdt", "cross"):
            return {"b" if st["pos"] else "a"}
        if k == "coil":
            return {"on"} if st["out"] else set()
        if k == "contact" and s.get("contact") == "CO":
            return {"closed" if self.master_out(e.tag) else "open"}
        if k in ("breaker", "rcd", "fuse", "switch", "contact"):
            return {"closed" if self.closures(e, s) else "open"}
        return set()

    # ------------------------------------------------------------ actions de l'utilisateur
    def clickable(self, eid):
        fi, e, s = self.byid.get(eid, (None, None, None))
        if not s:
            return None
        k = s["kind"]
        st = self.st[eid]
        if k in ("breaker", "rcd", "fuse", "spdt", "cross", "socket"):
            return "toggle"
        if k == "switch":
            return s.get("act", "toggle")
        if k == "thermal" and st["tripped"]:
            return "toggle"
        if k in ("supply3", "supply1") and st["blown"]:
            return "toggle"
        if st.get("burned"):
            return "toggle"
        if k == "coil":
            return "toggle"  # forçage : comme si l'automate (ou un essai manuel) commandait la bobine
        return None

    def actuate(self, eid, action):
        """action : press / release / click."""
        fi, e, s = self.byid.get(eid, (None, None, None))
        if not s:
            return False
        k, st = s["kind"], self.st[eid]
        mode = self.clickable(eid)
        if mode == "momentary":
            if action in ("press", "release"):
                held = [c for _fi, c, cs in self.items if cs["kind"] == "coil" and self.st[c.id]["out"]
                        and cs.get("mode", "normal") == "normal" and not self.st[c.id].get("forced")]
                st["pressed"] = action == "press"
                if action == "release" and s.get("contact", "NO") == "NO" and held:
                    self.update(0.0)
                    for c in held:
                        if not self.st[c.id]["out"]:
                            self.event(Err("warning", tr("{0} retombe dès qu'on relâche {1} : aucun contact "
                                                      "d'auto-maintien de {2} n'est câblé en parallèle du bouton "
                                                      "(normal seulement pour une commande « tant qu'on appuie »).").format(dtag(c), dtag(e), dtag(c)),
                                           [c.id, e.id], key=("maintien", c.id, e.id)))
                    return True
            else:
                return False
        elif mode == "toggle" and action == "click":
            if st.get("burned"):
                st["burned"] = False  # remplacement de l'appareil grillé
            elif k in ("breaker", "rcd", "fuse"):
                if st["tripped"]:
                    st.update(tripped=False, on=True, heat=0.0)
                    self.fault_wires = {w: d for w, d in self.fault_wires.items() if d != eid}
                else:
                    st["on"] = not st["on"]
            elif k == "thermal":
                st.update(tripped=False, heat=0.0)
            elif k in ("supply3", "supply1"):
                st["blown"] = False
                self.fault_wires = {w: d for w, d in self.fault_wires.items() if d != eid}
            elif k == "switch":
                st["pressed"] = not st["pressed"]
            elif k in ("spdt", "cross"):
                st["pos"] = not st["pos"]
            elif k == "socket":
                st["plugged"] = not st["plugged"]
            elif k == "coil":
                st["forced"] = not st.get("forced")
        else:
            return False
        self.update(0.0)
        return True

    # ------------------------------------------------------------ calcul électrique
    def solve(self):
        conn = self.conn
        n = conn.nnets
        br, src, fsrc = [], [], []

        def pk(e, pin): return conn.pin_key.get((e.id, pin))
        def pn(e, pin): return conn.pin_net(e.id, pin)

        def load(e, a, b, g, role="load"):
            if pn(e, a) is not None and pn(e, b) is not None and g > 0:
                br.append((e.id, pk(e, a), pk(e, b), pn(e, a), pn(e, b), g, role))

        for fi, e, s in self.items:
            k, st = s["kind"], self.st[e.id]
            if k in ("breaker", "rcd", "fuse", "thermal", "switch", "contact", "spdt", "cross"):
                for a, b in self.closures(e, s):
                    load(e, a, b, G_SW, ("pole", a, b))
            elif k in ("supply3", "supply1"):
                for name, *_ in M.pins(e):
                    if pn(e, name) is None:
                        continue
                    if name in PHASES:
                        if not st["blown"]:
                            src.append((e.id, pk(e, name), pn(e, name), G_SRC, PHASES[name], name))
                    else:
                        src.append((e.id, pk(e, name), pn(e, name), G_SRC, 0j, name))
            elif k == "earth":
                src.append((e.id, pk(e, "PE"), pn(e, "PE"), G_EARTH, 0j, "PE"))
            elif k in ("lamp", "load", "coil", "motor1"):
                if st.get("burned"):
                    continue
                V = max(e.fparam("V", 230), 1)
                P = e.fparam("P", 8 if k == "coil" else 60)
                ps = [t[0] for t in s["t"]]
                load(e, ps[0], ps[1], P / V ** 2)
            elif k == "socket":
                if st["plugged"]:
                    load(e, "L", "N", e.fparam("appareil", 2000) / 230 ** 2)
            elif k == "motor3":
                V = max(e.fparam("V", 400), 1)
                g = (e.fparam("P", 1500) / 3) / (V / math.sqrt(3)) ** 2
                if st["stalled"]:
                    g *= 6
                star = n
                n += 1
                for p in ("U", "V", "W"):
                    if pn(e, p) is not None:
                        br.append((e.id, pk(e, p), None, pn(e, p), star, g, ("wind", p)))
            elif k == "transfo":
                Vp = max(e.fparam("Vp", 230), 1)
                Vs = max(e.fparam("Vs", 24), 1)
                P = max(e.fparam("P", 100), 1)
                load(e, "P1", "P2", (0.03 * P + st["pl"]) / Vp ** 2)
                if pn(e, "S1") is not None and pn(e, "S2") is not None:
                    fsrc.append((e.id, pk(e, "S1"), pk(e, "S2"), pn(e, "S1"), pn(e, "S2"), 20 * (P / Vs) / Vs, st["vs"]))
            elif k == "psu":
                Vs = max(e.fparam("Vs", 24), 1)
                P = max(e.fparam("P", 60), 1)
                load(e, "L", "N", (5 + st["pl"]) / 230 ** 2)
                if pn(e, "+") is not None and pn(e, "-") is not None:
                    fsrc.append((e.id, pk(e, "+"), pk(e, "-"), pn(e, "+"), pn(e, "-"), 10 * (P / Vs) / Vs, st["vs"]))

        Y = np.zeros((n, n), complex)
        I = np.zeros(n, complex)
        for (_, ka, kb, na, nb, g, _r) in br:
            if na == nb:
                continue
            Y[na, na] += g; Y[nb, nb] += g; Y[na, nb] -= g; Y[nb, na] -= g
        for (_, k, nn, g, v, _r) in src:
            Y[nn, nn] += g
            I[nn] += g * v
        for (_, kp, km, np_, nm, g, v) in fsrc:
            if np_ == nm:
                continue
            Y[np_, np_] += g; Y[nm, nm] += g; Y[np_, nm] -= g; Y[nm, np_] -= g
            I[np_] += g * v
            I[nm] -= g * v
        Y[np.diag_indices(n)] += G_LEAK
        V = np.linalg.solve(Y, I) if n else np.zeros(0, complex)
        return {"V": V, "br": br, "src": src, "fsrc": fsrc}

    @staticmethod
    def branch_i(sol, b):
        V = sol["V"]
        return b[5] * (V[b[3]] - V[b[4]])

    def pole_currents(self, sol):
        out = defaultdict(list)
        for b in sol["br"]:
            if isinstance(b[6], tuple) and b[6][0] == "pole":
                out[b[0]].append(self.branch_i(sol, b))
        return out

    def src_currents(self, sol):
        V = sol["V"]
        out = defaultdict(dict)
        for (eid, k, nn, g, v, name) in sol["src"]:
            out[eid][name] = g * (v - V[nn])
        return out

    def vacross(self, sol, e, a, b):
        na, nb = self.conn.pin_net(e.id, a), self.conn.pin_net(e.id, b)
        if na is None or nb is None:
            return 0j
        return sol["V"][na] - sol["V"][nb]

    # ------------------------------------------------------------ courants dans les fils
    def wire_currents(self, sol):
        inj = defaultdict(complex)
        V = sol["V"]
        for b in sol["br"]:
            i = self.branch_i(sol, b)
            if b[1] is not None:
                inj[b[1]] -= i
            if b[2] is not None:
                inj[b[2]] += i
        for (eid, k, nn, g, v, name) in sol["src"]:
            if k is not None:
                inj[k] += g * (v - V[nn])
        for (eid, kp, km, np_, nm, g, v) in sol["fsrc"]:
            i = g * v - g * (V[np_] - V[nm])
            if kp is not None:
                inj[kp] += i
            if km is not None:
                inj[km] -= i
        adj = defaultdict(list)
        for ed in self.conn.edges:
            adj[ed[2]].append((ed[3], ed))
            adj[ed[3]].append((ed[2], ed))
        seen, out = set(), {}
        for root in adj:
            if root in seen:
                continue
            seen.add(root)
            order, parent, pedge, stack = [], {root: None}, {}, [root]
            while stack:
                k = stack.pop()
                order.append(k)
                for nb, ed in adj[k]:
                    if nb not in seen:
                        seen.add(nb)
                        parent[nb], pedge[nb] = k, ed
                        stack.append(nb)
            sub = {k: inj.get(k, 0j) for k in order}
            for k in reversed(order):
                p = parent[k]
                if p is None:
                    continue
                t, eid, ka, kb = pedge[k]
                i_ab = sub[k] if ka == k else -sub[k]
                if t == "wire":
                    out[eid] = i_ab
                sub[p] += sub[k]
        return out

    # ------------------------------------------------------------ boucle
    def update(self, dt):
        self.time += dt
        flips = defaultdict(int)
        converged = False
        sol = None
        for it in range(30):
            sol = self.solve()
            before = {eid: st.get("out") for eid, st in self.st.items() if "out" in st}
            changed = self.evaluate(sol, dt if it == 0 else 0.0)
            for eid, v in before.items():
                if self.st[eid]["out"] != v:
                    flips[eid] += 1
            if not changed:
                converged = True
                break
        if not converged:
            bad = [eid for eid, c in flips.items() if c >= 3] or list(flips)
            if bad:
                tags = ", ".join(dtag(self.byid[e][1]) for e in bad)
                self.event(Err("error", tr("Circuit instable : {0} s'active et se coupe en boucle "
                                        "(la bobine coupe sa propre alimentation ?).").format(tags), bad, key=("osc", tuple(bad))))
        self.sol = sol
        self.results(sol)

    def event(self, err):
        if any(ev.key == err.key for ev in self.events[-30:]):
            return
        err.time = self.time
        self.events.append(err)
        self.version += 1

    def trip(self, e, kind, msg, sol=None, I=0.0):
        st = self.st[e.id]
        st["tripped"] = True
        if "on" in st:
            st["on"] = True
        wires = []
        if sol is not None and I > 0:
            wi = self.wire_currents(sol)
            wires = [w for w, i in wi.items() if abs(i) > 0.3 * I]
            for w in wires:
                self.fault_wires[w] = e.id
        self.event(Err("error", msg, [e.id], wires, key=(kind, e.id, round(self.time, 1))))

    def evaluate(self, sol, dt):
        V = sol["V"]
        poles = self.pole_currents(sol)
        # 1. déclenchement magnétique (court-circuit)
        over = []
        for fi, e, s in self.items:
            k, st = s["kind"], self.st[e.id]
            if k in ("breaker", "fuse") and st["on"] and not st["tripped"]:
                In = max(e.fparam("In", 16), 0.1)
                Imax = max((abs(i) for i in poles.get(e.id, [])), default=0)
                thr = In * (6 if k == "fuse" else CURVE.get(str(e.param("courbe", "C")), 10))
                if Imax > thr:
                    over.append((In, e.id, e, Imax))
        if over:
            In, _, e, I = min(over)
            sc = self.src_currents(sol)
            names = sorted({n for d in sc.values() for n, i in d.items() if abs(i) > 0.2 * I})
            self.trip(e, "cc", tr("Court-circuit {0} : {1} ({2:g} A) a déclenché. "
                               "Courant de défaut : {3:.0f} A.").format(self.fault_type(names), dtag(e), In, I), sol, I)
            return True
        # 2. court-circuit non protégé : le réseau saute
        for eid, d in self.src_currents(sol).items():
            st = self.st[eid]
            if st.get("blown") is False:
                big = {n: abs(i) for n, i in d.items() if abs(i) > SUPPLY_LIMIT}
                if big:
                    e = self.byid[eid][1]
                    I = max(big.values())
                    names = sorted(n for n, i in d.items() if abs(i) > 0.2 * I)
                    st["blown"] = True
                    wi = self.wire_currents(sol)
                    wires = [w for w, i in wi.items() if abs(i) > 0.3 * I]
                    for w in wires:
                        self.fault_wires[w] = eid
                    self.event(Err("error", tr("Court-circuit {0} NON PROTÉGÉ ({1:.0f} A) : "
                                            "aucun disjoncteur ni fusible n'a coupé, le réseau a disjoncté. "
                                            "Ajoute une protection en tête du circuit. Clique sur le réseau "
                                            "pour le réarmer.").format(self.fault_type(names), I), [eid], wires, key=("ccnp", eid, round(self.time, 1))))
                    return True
        # 3. différentiel
        for fi, e, s in self.items:
            k, st = s["kind"], self.st[e.id]
            if (k == "rcd" or (k == "breaker" and e.param("IDn"))) and st["on"] and not st["tripped"]:
                leak = abs(sum(poles.get(e.id, []), 0j)) * 1000
                IDn = e.fparam("IDn", 30)
                if leak > IDn:
                    self.trip(e, "diff", tr("Fuite à la terre : {0} ({1:g} mA) a déclenché (fuite {2:.0f} mA). "
                                         "Causes possibles : phase ou neutre relié au PE, neutres de deux circuits "
                                         "mélangés, défaut d'isolement.").format(dtag(e), IDn, leak))
                    return True
        # 4. thermique (surcharge)
        if dt > 0:
            for fi, e, s in self.items:
                k, st = s["kind"], self.st[e.id]
                if k not in ("breaker", "fuse", "thermal") or st["tripped"] or (k != "thermal" and not st["on"]):
                    continue
                In = max(e.fparam("Ir" if k == "thermal" else "In", 16), 0.01)
                I = max((abs(i) for i in poles.get(e.id, [])), default=0)
                st["I"] = I
                if I > 1.05 * In:
                    st["heat"] += ((I / In) ** 2 - 1) * dt
                else:
                    st["heat"] = max(0.0, st["heat"] - dt * 0.5)
                if st["heat"] >= HEAT_TRIP:
                    if k == "thermal":
                        msg = (tr("Surcharge moteur : relais thermique {0} déclenché ({1:.1f} A pour {2:g} A). "
                               "Son contact 95-96 doit couper la commande. Clique dessus pour le réarmer.").format(dtag(e), I, In))
                    else:
                        msg = tr("Surcharge : {0} ({1:g} A) traversé par {2:.1f} A → déclenchement thermique.").format(dtag(e), In, I)
                    self.trip(e, "surcharge", msg)
                    return True
        # 5. récepteurs détruits par une surtension
        for fi, e, s in self.items:
            k, st = s["kind"], self.st[e.id]
            if k in ("lamp", "load", "coil", "motor1") and not st.get("burned"):
                ps = [t[0] for t in s["t"]]
                v = abs(self.vacross(sol, e, ps[0], ps[1]))
                Vr = e.fparam("V", 230)
                if v > 1.3 * Vr and v > 20:
                    st["burned"] = True
                    if k == "coil":
                        st.update(en=False, out=False)
                    self.event(Err("error", tr("{0} détruit : alimenté en {1:.0f} V au lieu de {2:g} V. "
                                            "Clique dessus pour le remplacer.").format(dtag(e), v, Vr), [e.id], key=("burn", e.id, round(self.time, 1))))
                    return True
            if k == "motor3":
                vs = self.line_voltages(sol, e)
                Vr = e.fparam("V", 400)
                if max(vs) > 1.3 * Vr and not st["burned"]:
                    st["burned"] = True
                    self.event(Err("error", tr("{0} détruit : {1:.0f} V entre phases au lieu de {2:g} V.").format(dtag(e), max(vs), Vr),
                                   [e.id], key=("burn", e.id, round(self.time, 1))))
                stalled = max(vs) > 0.6 * Vr and min(vs) < 0.8 * Vr
                if stalled != st["stalled"]:
                    st["stalled"] = stalled
                    return True
        # 6. bobines et temporisations
        changed = False
        for fi, e, s in self.items:
            if s["kind"] != "coil":
                continue
            st = self.st[e.id]
            v = 0 if st["burned"] else abs(self.vacross(sol, e, "A1", "A2"))
            Vr = e.fparam("V", 230)
            en = st["en"]
            if not en and v >= 0.8 * Vr:
                en = True
            elif en and v < 0.5 * Vr:
                en = False
            if st.get("forced"):
                en = True
            rising = en and not st["en"]
            st["en"] = en
            mode, T, out = s.get("mode", "normal"), e.fparam("t", 3), st["out"]
            if mode == "normal":
                out = en
            elif mode == "ton":
                if en:
                    st["t0"] = st["t0"] if st["t0"] is not None else self.time
                    out = self.time - st["t0"] >= T
                else:
                    st["t0"], out = None, False
            elif mode == "toff":
                if en:
                    out, st["t1"] = True, None
                elif out:
                    st["t1"] = st["t1"] if st["t1"] is not None else self.time
                    if self.time - st["t1"] >= T:
                        out, st["t1"] = False, None
            elif mode == "impulse":
                if rising:
                    out = not out
            elif mode == "stair":
                if en:
                    out, st["t1"] = True, self.time + T
                elif out and st["t1"] is not None and self.time >= st["t1"]:
                    out = False
            if out != st["out"]:
                st["out"] = out
                changed = True
        # 7. secondaires des transformateurs et alimentations
        for fi, e, s in self.items:
            k, st = s["kind"], self.st[e.id]
            if k == "transfo":
                vs = self.vacross(sol, e, "P1", "P2") * e.fparam("Vs", 24) / max(e.fparam("Vp", 230), 1)
            elif k == "psu":
                vin = abs(self.vacross(sol, e, "L", "N"))
                vs = complex(e.fparam("Vs", 24)) if vin > 180 else 0j
            else:
                continue
            if abs(vs - st["vs"]) > 0.01 * max(abs(vs), 1):
                st["vs"] = vs
                changed = True
        return changed

    @staticmethod
    def fault_type(names):
        ph = [n for n in names if n in PHASES]
        if len(ph) >= 2:
            return tr("entre phases (") + "–".join(ph) + ")"
        if ph and "N" in names:
            return tr("phase–neutre")
        if ph and "PE" in names:
            return tr("phase–terre")
        return ""

    def line_voltages(self, sol, e):
        return [abs(self.vacross(sol, e, a, b)) for a, b in (("U", "V"), ("V", "W"), ("W", "U"))]

    # ------------------------------------------------------------ courant continu / alternatif
    def dc_nets(self):
        """Nœuds alimentés en courant continu : tout ce qui est relié galvaniquement au + ou au − d'une
        alimentation à découpage (les transformateurs et alimentations isolent les deux côtés)."""
        if getattr(self, "_dc_nets", None) is not None:
            return self._dc_nets
        conn = self.conn
        parent = list(range(conn.nnets))

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        def join(e, names):
            ns = [conn.pin_net(e.id, n) for n in names if n != "PE"]
            ns = [n for n in ns if n is not None]
            for n in ns[1:]:
                ra, rb = find(ns[0]), find(n)
                if ra != rb:
                    parent[ra] = rb
        dc_seeds = []
        for fi, e, s in self.items:
            k = s["kind"]
            names = [t[0] for t in s["t"]]
            if k not in DC_PASS:
                continue  # appareils à plusieurs circuits (automate, carte d'E/S, variateur…) : pas de liaison
            if k == "psu":
                join(e, ["L", "N"])
                join(e, ["+", "-"])
                dc_seeds += [conn.pin_net(e.id, "+"), conn.pin_net(e.id, "-")]
            elif k == "transfo":
                join(e, ["P1", "P2"])
                join(e, ["S1", "S2"])
            elif s.get("poles") and k not in ("spdt", "cross") and s.get("contact") != "CO":
                for a, b in s["poles"]:
                    join(e, [a, b])
            else:
                join(e, names)
        roots = {find(n) for n in dc_seeds if n is not None}
        self._dc_nets = {n for n in range(conn.nnets) if find(n) in roots}
        return self._dc_nets

    # ------------------------------------------------------------ résultats pour l'affichage
    def results(self, sol):
        V = sol["V"]
        conn = self.conn
        live = []
        # super-nœuds (reliés par contacts fermés) et nature des potentiels
        parent = list(range(conn.nnets))

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a
        for b in sol["br"]:
            if isinstance(b[6], tuple) and b[6][0] == "pole" and b[4] < conn.nnets:
                ra, rb = find(b[3]), find(b[4])
                if ra != rb:
                    parent[ra] = rb
        labels = defaultdict(set)
        for (eid, k, nn, g, v, name) in sol["src"]:
            if abs(v) > 0 or name in ("N", "PE"):
                labels[find(nn)].add(name)
        for (eid, kp, km, np_, nm, g, v) in sol["fsrc"]:
            if abs(v) > 1:
                kind = self.byid[eid][2]["kind"]
                labels[find(np_)].add("+" if kind == "psu" else "S1")
                labels[find(nm)].add("-" if kind == "psu" else "S2")
        wi = self.wire_currents(sol)
        dcn = self.dc_nets()
        self.wire_info = {}
        pe_current = []
        for wid, (ka, kb) in conn.wire_keys.items():
            n = conn.net[ka]
            lab = labels.get(find(n), set())
            i = wi.get(wid, 0j)
            ref = max(REFS, key=lambda r: abs((i * r.conjugate()).real) / abs(r))
            d = 1 if (i * ref.conjugate()).real >= 0 else -1
            self.wire_info[wid] = {"labels": lab, "v": abs(V[n]), "i": abs(i), "dir": d,
                                   "ic": i, "dc": n in dcn, "fault": wid in self.fault_wires}
            if lab == {"PE"} and abs(i) > 0.05:
                pe_current.append(wid)
        if pe_current:
            live.append(Err("error", tr("Courant dans le conducteur de protection PE : le PE sert de neutre "
                                     "ou une masse est en défaut."), wires=pe_current, key=("pe",)))
        # sectionneurs et contacteurs : courant supérieur au calibre
        pc = self.pole_currents(sol)
        for fi, e, s in self.items:
            if s["kind"] in ("switch", "contact") and "In" in s["params"]:
                In = max(e.fparam("In", 32), 0.01)
                I = max((abs(i) for i in pc.get(e.id, [])), default=0)
                if I > 1.05 * In:
                    live.append(Err("warning", tr("{0} : courant de {1:.1f} A supérieur à son calibre de {2:g} A "
                                               "(risque d'échauffement). Choisis un calibre plus grand.").format(dtag(e), I, In),
                                    [e.id], key=("calibre", e.id)))
        # récepteurs
        self.el_info = {}
        for fi, e, s in self.items:
            k, st = s["kind"], self.st[e.id]
            info = {}
            if k in ("lamp", "load", "coil", "motor1"):
                ps = [t[0] for t in s["t"]]
                v = abs(self.vacross(sol, e, ps[0], ps[1]))
                Vr = max(e.fparam("V", 230), 1)
                info["v"] = v
                info["bright"] = 0 if st.get("burned") or v < 0.3 * Vr else min(1.0, (v / Vr) ** 2)
                info["on"] = info["bright"] > 0 if k != "coil" else st["out"]
                info["burned"] = st.get("burned", False)
                info["en"] = st.get("en", False)
                info["forced"] = st.get("forced", False)
                if not st.get("burned") and 0.1 * Vr < v < 0.75 * Vr:
                    what = tr("la bobine ne colle pas") if k == "coil" else tr("fonctionnement anormal")
                    live.append(Err("warning", tr("{0} : tension insuffisante ({1:.0f} V au lieu de {2:g} V), "
                                               "{3}. Récepteurs branchés en série ?").format(dtag(e), v, Vr, what), [e.id], key=("uv", e.id)))
                if k == "lamp" and v < 0.1 * Vr:
                    va, vb = (abs(V[conn.pin_net(e.id, p)]) if conn.pin_net(e.id, p) is not None else 0 for p in ps[:2])
                    if v > 0.002 * Vr and max(va, vb) > 100:
                        # un courant le traverse : il est en série avec un autre récepteur (bobine, lampe...)
                        live.append(Err("warning", tr("{0} ne reçoit que {1:.0f} V sur {2:g} V : il est branché en série "
                                                   "avec un autre récepteur (une bobine ?). Branche-le en parallèle, "
                                                   "directement entre la phase et le neutre, comme la bobine.").format(dtag(e), v, Vr),
                                        [e.id], key=("serie", e.id)))
                    elif max(va, vb) > 100:
                        live.append(Err("warning", tr("{0} est éteint mais reste à {1:.0f} V par rapport "
                                                   "à la terre : l'interrupteur coupe sans doute le neutre au lieu "
                                                   "de la phase (danger au changement d'ampoule).").format(dtag(e), max(va, vb)), [e.id],
                                        key=("neutre", e.id)))
            elif k == "motor3":
                vs = self.line_voltages(sol, e)
                Vr = e.fparam("V", 400)
                run = min(vs) > 0.8 * Vr and not st["burned"]
                info.update(run=run, stalled=st["stalled"], burned=st["burned"])
                if run:
                    vu = self.vacross(sol, e, "U", "V")
                    vv = self.vacross(sol, e, "V", "W")
                    ang = math.degrees(cmath.phase(vv / vu)) if abs(vu) > 1 else -120
                    info["dir"] = 1 if ang < 0 else -1
                if st["stalled"]:
                    live.append(Err("error", tr("{0} : une phase manque (marche en monophasé), le moteur force "
                                             "et chauffe.").format(dtag(e)), [e.id], key=("mono", e.id)))
                elif 0.1 * Vr < min(vs) < 0.8 * Vr:
                    live.append(Err("warning", tr("{0} : tension insuffisante ({1:.0f} V).").format(dtag(e), min(vs)), [e.id],
                                    key=("uvm", e.id)))
            elif k == "socket":
                v = abs(self.vacross(sol, e, "L", "N"))
                info.update(v=v, plugged=st["plugged"], on=st["plugged"] and v > 150)
            elif k in ("transfo", "psu"):
                info["vs"] = abs(st["vs"])
                i = 0.0
                for (eid, kp, km, np_, nm, g, vv) in sol["fsrc"]:
                    if eid == e.id:
                        i = abs(g * vv - g * (V[np_] - V[nm]))
                In = e.fparam("P", 100) / max(e.fparam("Vs", 24), 1)
                st["pl"] = abs(st["vs"]) * i
                if i > 1.5 * In:
                    live.append(Err("error", tr("{0} en surcharge ou court-circuit au secondaire "
                                             "({1:.1f} A pour {2:.1f} A).").format(dtag(e), i, In), [e.id], key=("tr", e.id)))
            elif k in ("breaker", "rcd", "fuse", "thermal"):
                info.update(tripped=st["tripped"], on=st.get("on", True), I=st.get("I", 0), heat=st.get("heat", 0))
            elif k in ("supply3", "supply1"):
                info["blown"] = st["blown"]
            info["states"] = self.draw_states(e.id)
            self.el_info[e.id] = info
        if [x.key for x in live] != [x.key for x in self.live]:
            self.version += 1
        self.live = live

    def errors(self):
        return self.live + list(reversed(self.events))
