# -*- coding: utf-8 -*-
"""Interface : fenêtre principale, folios, outils de dessin, propriétés, simulation animée."""
import json
import cmath
import math
import os
import time

from PyQt5.QtCore import Qt, QRectF, QPointF, QTimer, QMimeData, QSize, QMarginsF, pyqtSignal
from PyQt5.QtGui import (QPainter, QPen, QBrush, QColor, QFont, QFontMetricsF, QPainterPath, QPainterPathStroker,
                         QTransform, QIcon, QPixmap, QKeySequence, QRadialGradient, QDrag, QImage, QPolygonF,
                         QPageSize, QPageLayout)
from PyQt5.QtWidgets import (QApplication, QMainWindow, QGraphicsScene, QGraphicsView, QGraphicsItem, QWidget,
                             QDockWidget, QTreeWidget, QTreeWidgetItem, QLineEdit, QVBoxLayout, QHBoxLayout,
                             QFormLayout, QLabel, QComboBox, QListWidget, QListWidgetItem, QTabWidget, QAction,
                             QToolBar, QFileDialog, QMessageBox, QInputDialog, QDialog, QTableWidget,
                             QTableWidgetItem, QPushButton, QScrollArea, QHeaderView, QAbstractItemView,
                             QStyle, QMenu, QCheckBox, QToolTip, QToolButton, QSizePolicy, QPlainTextEdit, QTabBar)
AC_VIS_HZ = 1.0  # fréquence d'affichage du va-et-vient alternatif (50 Hz réels, ralentis)

from PyQt5.QtPrintSupport import QPrinter, QPrintDialog

import checks
import textlayout as TL
import model as M
import reports
import sim as SIM
import symbols as S
import i18n
from i18n import tr

APP_NAME = "Labothapp Electric Scheme"
MIME = "application/x-editeur-elec-symbol"
CLIP_MIME = "application/x-editeur-elec-selection"

WIRE_COLORS = {"": None, "noir": "#111111", "marron": "#8B4513", "gris": "#808080", "bleu": "#1E64DC",
               "vert/jaune": "PE", "rouge": "#D00000", "orange": "#F08C00", "violet": "#7B2CBF"}
SIM_COLORS = {"L1": "#8B4513", "L2": "#111111", "L3": "#7A7A7A", "N": "#1E64DC", "PE": "PE",
              "+": "#D00000", "-": "#1E3A8A", "S1": "#7B2CBF", "S2": "#3FA7D6"}
LAMP_COLORS = {"vert": "#3DDC84", "rouge": "#FF4040", "orange": "#FFA500", "blanc": "#FFFFF0",
               "bleu": "#4DA3FF", "jaune": "#FFE14D"}
PHASE_LABELS = ("L1", "L2", "L3")


# ---------------------------------------------------------------- dessin des symboles

def sym_transform(el):
    a = math.radians(el.rot)
    c, s = round(math.cos(a)), round(math.sin(a))
    sx = -1 if el.mirror else 1
    return QTransform(sx * c, sx * s, -s, c, 0, 0)


def rest_states(s):
    k = s.get("kind")
    if k in ("spdt", "cross"):
        return {"a"}
    if k in ("switch", "contact"):
        return {"closed"} if s.get("contact") == "NC" else {"open"}
    if k in ("breaker", "rcd"):
        return {"open"}
    return set()


def draw_prims(p, prims, states, color, width=1.4, texts=True, use_col=True):
    base = QPen(QColor(color), width)
    base.setCapStyle(Qt.RoundCap)
    base.setJoinStyle(Qt.RoundJoin)
    for prim in prims:
        o = prim[-1] if isinstance(prim[-1], dict) else {}
        w = o.get("when")
        if w and w not in states:
            continue
        k = prim[0]
        if k == "T" and not texts:
            continue
        pen = QPen(base)
        if use_col and o.get("col"):
            pen.setColor(QColor(o["col"]))
        if o.get("dash"):
            pen.setStyle(Qt.DashLine)
            pen.setDashPattern([3, 3])
        if o.get("w"):
            pen.setWidthF(o["w"])
        p.setPen(pen)
        fill = o.get("fill")
        p.setBrush(QColor(color) if fill == "black" else (QColor(fill) if fill and fill != "none" else Qt.NoBrush))
        if k == "L":
            p.drawLine(QPointF(prim[1], prim[2]), QPointF(prim[3], prim[4]))
        elif k == "R":
            p.drawRect(QRectF(prim[1], prim[2], prim[3], prim[4]))
        elif k == "C":
            p.drawEllipse(QPointF(prim[1], prim[2]), prim[3], prim[3])
        elif k == "O":
            p.drawEllipse(QRectF(prim[1], prim[2], prim[3], prim[4]))
        elif k == "A":
            r = prim[3]
            p.drawArc(QRectF(prim[1] - r, prim[2] - r, 2 * r, 2 * r), int(prim[4] * 16), int(prim[5] * 16))
        elif k == "P":
            poly = QPolygonF([QPointF(q[0], q[1]) for q in prim[1]])
            if o.get("closed"):
                p.drawPolygon(poly)
            else:
                p.drawPolyline(poly)
        elif k == "T":
            draw_text_centered(p, prim[1], prim[2], tr(prim[3]), prim[4], color)


def draw_text_centered(p, x, y, text, size, color):
    f = QFont("Arial")
    f.setPixelSize(max(4, int(size)))
    p.setFont(f)
    p.setPen(QColor(color))
    p.drawText(QRectF(x - 100, y - size, 200, size * 2), Qt.AlignCenter, text)


def symbol_icon(sym, size=44):
    pm = QPixmap(size, size)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    x0, y0, x1, y1 = S.bbox(sym)
    w, h = max(x1 - x0, 1), max(y1 - y0, 1)
    k = min((size - 6) / w, (size - 6) / h, 1.4)
    p.translate(size / 2 - (x0 + x1) / 2 * k, size / 2 - (y0 + y1) / 2 * k)
    p.scale(k, k)
    draw_prims(p, sym["g"], rest_states(sym), "#202020", 1.6 / max(k, 0.5), texts=k > 0.6)
    p.end()
    return QIcon(pm)


def font(px, bold=False):
    f = QFont("Arial")
    f.setPixelSize(px)
    f.setBold(bold)
    return f


# ---------------------------------------------------------------- éléments graphiques

class ElementItem(QGraphicsItem):
    def __init__(self, win, el):
        super().__init__()
        self.win, self.el = win, el
        self.setFlag(QGraphicsItem.ItemIsSelectable)
        self.setZValue(1)
        self.setPos(el.x, el.y)
        self.layout()

    def layout(self):
        self.prepareGeometryChange()
        el = self.el
        x0, y0, x1, y1 = M.element_bbox(el)
        self.body = QRectF(x0 - el.x, y0 - el.y, x1 - x0, y1 - y0)
        s = el.symbol()
        self.lines = []
        if s and s["kind"] == "link":
            pass
        elif el.tag:
            t = f"-{el.tag}" + (f":{el.param('num')}" if s and s["kind"] == "borne" and el.param("num") else "")
            self.lines.append((t, font(10, True), "#000000"))
        if el.label:
            self.lines.append((el.label, font(8), "#555555"))
        self.xref_start = len(self.lines)
        if not (s and s["kind"] == "link"):   # un renvoi affiche sa référence croisée à la place de son nom
            for x in self.win.xref.get(el.id, []):
                self.lines.append((x, font(7), "#1E50A0"))
        fm_h = sum(QFontMetricsF(f).height() for _, f, _ in self.lines)
        wmax = max([QFontMetricsF(f).horizontalAdvance(t) for t, f, _ in self.lines] or [0])
        self.text_pos = QPointF(self.body.right() + 5, self.body.center().y() - fm_h / 2)
        self.text_rect = QRectF(self.text_pos.x(), self.text_pos.y(), wmax + 2, fm_h + 2)
        self.leader = False
        self.rect = self.body.united(self.text_rect).adjusted(-30, -30, 30, 30)
        if s and s["kind"] == "link":
            self.rect = self.rect.adjusted(-60, 0, 60, 0)

    def link_text(self):
        """Texte d'un renvoi : la référence croisée (« /2-2A ») du renvoi lié, sinon son nom. Renvoie (x, y, texte)."""
        el = self.el
        refs = [r.split(" ", 1)[1] for r in self.win.xref.get(el.id, []) if r[:1] in "→←" and " " in r]
        text = " ".join(refs) if refs else str(el.param("nom", ""))
        w = QFontMetricsF(font(9)).horizontalAdvance(text)
        nx, ny = el.symbol().get("name_at", (29, 0))
        nx = (14 + w / 2) * (1 if nx > 0 else -1)
        x, y = M.transform(el, nx, ny)
        return x, y, text

    def inner_text_rects(self):
        """Textes dessinés par le symbole lui-même (coordonnées de la page)."""
        el, s, out = self.el, self.el.symbol(), []
        if not s:
            return out

        def add(x, y, text, size):
            if not str(text).strip():
                return
            fm = QFontMetricsF(font(max(4, int(size))))
            w, h = fm.horizontalAdvance(str(text)), fm.height()
            out.append((x - w / 2 - 1, y - h / 2, x + w / 2 + 1, y + h / 2))
        for prim in s["g"]:
            if prim[0] == "T":
                x, y = M.transform(el, prim[1], prim[2])
                add(x, y, tr(prim[3]), prim[4])
        if s["kind"] == "link":
            x, y, t = self.link_text()
            add(x, y, t, 9)
        return out

    def text_size(self):
        return self.text_rect.width(), self.text_rect.height() if self.lines else 0

    def set_text_pos(self, x, y):
        """Place le bloc de texte (coordonnées de la page) ; trait de rappel s'il est éloigné du symbole."""
        self.prepareGeometryChange()
        self.text_pos = QPointF(x - self.el.x, y - self.el.y)
        self.text_rect = QRectF(self.text_pos.x(), self.text_pos.y(), self.text_rect.width(), self.text_rect.height())
        b, t = self.body, self.text_rect
        dx = max(b.left() - t.right(), t.left() - b.right(), 0)
        dy = max(b.top() - t.bottom(), t.top() - b.bottom(), 0)
        self.leader = dx + dy > 14
        self.rect = self.body.united(self.text_rect).adjusted(-30, -30, 30, 30)

    def boundingRect(self):
        return self.rect

    def xref_at(self, scene_pt, with_dist=False):
        """Numéro de la référence croisée (« /3.B2 ») sous le point, ou None
        (avec with_dist : (numéro, distance au milieu de la ligne))."""
        q = self.mapFromScene(scene_pt)
        none = (None, 1e9) if with_dist else None
        if not self.text_rect.adjusted(-2, -1, 2, 1).contains(q):
            return none
        y = self.text_pos.y()
        for i, (text, f, c) in enumerate(self.lines):
            fm = QFontMetricsF(f)
            h = fm.height()
            if y <= q.y() < y + h:
                if i < self.xref_start or q.x() > self.text_pos.x() + fm.horizontalAdvance(text) + 3:
                    return none
                j = i - self.xref_start
                # textes superposés : la ligne la plus proche en hauteur, puis celle qui commence le plus près
                dist = abs(q.y() - (y + h / 2)) * 10 + (q.x() - self.text_pos.x())
                return (j, dist) if with_dist else j
            y += h
        return none

    def shape(self):
        path = QPainterPath()
        path.addRect(self.body.adjusted(-3, -3, 3, 3))
        path.addRect(self.text_rect)
        return path

    def paint(self, p, opt, widget=None):
        el, s, win = self.el, self.el.symbol(), self.win
        p.setRenderHint(QPainter.Antialiasing)
        if not s:
            p.setPen(QPen(Qt.red, 1, Qt.DashLine))
            p.drawRect(QRectF(-10, -10, 20, 20))
            draw_text_centered(p, 0, 0, "?", 12, "#D00000")
            return
        sim = win.sim
        info = sim.el_info.get(el.id, {}) if sim else {}
        states = info.get("states", set()) if sim else rest_states(s)
        color = "#1060D0" if self.isSelected() and not sim else "#000000"
        k = s["kind"]
        p.save()
        p.setTransform(sym_transform(el), True)
        # effets de simulation sous le dessin
        if sim:
            if k == "lamp" and info.get("bright", 0) > 0:
                b = info["bright"]
                c = QColor(LAMP_COLORS.get(el.param("couleur", ""), "#FFD84D") if el.param("couleur") else "#FFD84D")
                g = QRadialGradient(QPointF(0, 0), 8 + 16 * b)
                c1 = QColor(c); c1.setAlpha(230)
                c2 = QColor(c); c2.setAlpha(0)
                g.setColorAt(0, c1); g.setColorAt(0.45, c1); g.setColorAt(1, c2)
                p.setPen(Qt.NoPen); p.setBrush(QBrush(g))
                p.drawEllipse(QPointF(0, 0), 8 + 16 * b, 8 + 16 * b)
            elif k == "coil" and info.get("on"):
                p.setPen(Qt.NoPen); p.setBrush(QColor("#9BE7A5"))
                p.drawRect(QRectF(-12, -8, 24, 16))
            elif k == "coil" and info.get("en"):
                p.setPen(Qt.NoPen); p.setBrush(QColor("#FFE9A8"))   # temporisation en cours
                p.drawRect(QRectF(-12, -8, 24, 16))
            elif k == "load" and info.get("on"):
                look = s.get("look")
                p.setPen(Qt.NoPen)
                p.setBrush(QColor("#FF8A3D") if look == "heater" else QColor("#9BE7A5"))
                if look == "heater":
                    p.drawRect(QRectF(-12, -10, 24, 20))
                elif look == "valve":
                    p.drawRect(QRectF(-12, -8, 24, 16))
                elif look in ("fan", "pump"):
                    p.drawEllipse(QPointF(0, 0), 13, 13)
            elif k == "socket" and info.get("on"):
                p.setPen(Qt.NoPen); p.setBrush(QColor("#9BE7A5"))
                p.drawEllipse(QPointF(0, 2), 12, 10)
            elif k == "motor3" and info.get("run"):
                p.setPen(Qt.NoPen); p.setBrush(QColor("#CFF5D4"))
                p.drawEllipse(QPointF(0, 10), 20, 20)
            elif k == "motor1" and info.get("on"):
                p.setPen(Qt.NoPen); p.setBrush(QColor("#CFF5D4"))
                p.drawEllipse(QPointF(0, 10), 16, 16)
        draw_prims(p, s["g"], states, color, 1.4, texts=False, use_col=not (self.isSelected() and not sim))
        if sim:
            t = sim.time
            if k in ("motor3", "motor1") and (info.get("run") or info.get("on")):
                ang = t * 300 * info.get("dir", 1)
                cx, cy, r = 0, 10, (15 if k == "motor3" else 12)
                p.setPen(QPen(QColor("#0A7D28"), 2))
                for i in range(3):
                    a = math.radians(ang + i * 120)
                    p.drawLine(QPointF(cx + math.cos(a) * r * 0.35, cy + math.sin(a) * r * 0.35),
                               QPointF(cx + math.cos(a) * r, cy + math.sin(a) * r))
            if k == "load" and s.get("look") == "bell" and info.get("on"):
                p.setPen(QPen(QColor("#D00000"), 1.2))
                d = 2 if int(t * 12) % 2 else 0
                for r in (14, 18):
                    p.drawArc(QRectF(-r - d, 4 - r, 2 * r, 2 * r), 30 * 16, 40 * 16)
                    p.drawArc(QRectF(-r + d, 4 - r, 2 * r, 2 * r), 110 * 16, 40 * 16)
            if info.get("burned"):
                p.setPen(QPen(QColor("#D00000"), 2.5))
                b = QRectF(-10, -10, 20, 20) if k != "motor3" else QRectF(-15, -5, 30, 30)
                p.drawLine(b.topLeft(), b.bottomRight())
                p.drawLine(b.topRight(), b.bottomLeft())
        p.restore()
        # textes du symbole (jamais tournés ni inversés)
        for prim in s["g"]:
            if prim[0] == "T":
                x, y = M.transform(el, prim[1], prim[2])
                draw_text_centered(p, x - el.x, y - el.y, tr(prim[3]), prim[4], color)
        if k == "link":
            x, y, t = self.link_text()
            draw_text_centered(p, x - el.x, y - el.y, t, 9, color)
        # repère, fonction, références croisées
        if self.leader and self.lines:
            b, t = self.body, self.text_rect
            px = min(max(t.center().x(), b.left()), b.right())
            py = min(max(t.center().y(), b.top()), b.bottom())
            qx = min(max(px, t.left()), t.right())
            qy = min(max(py, t.top()), t.bottom())
            p.setPen(QPen(QColor("#8A8A8A"), 0.7, Qt.DotLine))
            p.drawLine(QPointF(px, py), QPointF(qx, qy))
        y = self.text_pos.y()
        for text, f, c in self.lines:
            fm = QFontMetricsF(f)
            p.setFont(f)
            p.setPen(QColor(c if not self.isSelected() or sim else "#1060D0"))
            p.drawText(QPointF(self.text_pos.x(), y + fm.ascent()), text)
            y += fm.height()
        # bornes libres (mode édition)
        if not sim:
            p.setPen(QPen(QColor("#E03030"), 1))
            p.setBrush(Qt.NoBrush)
            for name, x, yy, d in M.pins(el):
                if (el.id, name) not in win.connected:
                    p.drawEllipse(QPointF(x - el.x, yy - el.y), 2.5, 2.5)
        else:
            if info.get("tripped") or info.get("blown"):
                f = font(8, True)
                p.setFont(f)
                txt = tr("SAUTÉ") if info.get("blown") else tr("DÉCLENCHÉ")
                r = QRectF(self.body.left() - 2, self.body.bottom() + 9, QFontMetricsF(f).horizontalAdvance(txt) + 6, 12)
                p.setPen(Qt.NoPen)
                p.setBrush(QColor(255, 255, 255, 230))
                p.drawRect(r)
                p.setPen(QColor("#D00000"))
                p.drawText(r, Qt.AlignCenter, txt)
            elif info.get("forced"):
                f = font(8, True)
                p.setFont(f)
                txt = tr("FORCÉE")
                r = QRectF(self.body.left() - 2, self.body.bottom() + 9, QFontMetricsF(f).horizontalAdvance(txt) + 6, 12)
                p.setPen(Qt.NoPen)
                p.setBrush(QColor("#FFE8B0"))
                p.drawRect(r)
                p.setPen(QColor("#A05A00"))
                p.drawText(r, Qt.AlignCenter, txt)
            elif info.get("heat", 0) > 0.05:
                w = min(1, info["heat"] / SIM.HEAT_TRIP) * 30
                p.setPen(Qt.NoPen)
                p.setBrush(QColor("#FF8A00"))
                p.drawRect(QRectF(self.body.left(), self.body.bottom() + 4, w, 3))
            if k in ("transfo", "psu") and info.get("vs", 0) > 1:
                p.setFont(font(7)); p.setPen(QColor("#0A7D28"))
                p.drawText(QPointF(self.body.left(), self.body.bottom() + 10), f"{info['vs']:.0f} V")
        if win.is_flashing(el.id):
            p.setPen(QPen(QColor("#FF1E1E"), 2.5))
            p.setBrush(Qt.NoBrush)
            p.drawRoundedRect(self.body.adjusted(-6, -6, 6, 6), 4, 4)
        elif sim and win.sim.clickable(el.id) and win.hover_id == el.id:
            p.setPen(QPen(QColor("#1060D0"), 1.5, Qt.DashLine))
            p.setBrush(Qt.NoBrush)
            p.drawRoundedRect(self.body.adjusted(-5, -5, 5, 5), 4, 4)


class WireItem(QGraphicsItem):
    def __init__(self, win, wire, wires=None):
        super().__init__()
        self.win, self.wire, self.wires = win, wire, wires
        self.setFlag(QGraphicsItem.ItemIsSelectable)
        self.setZValue(2)
        self.refresh()

    HOP = 4   # rayon des ponts aux croisements

    def crossings(self, a, b):
        """Abscisses où le segment horizontal a-b croise (sans connexion) un segment vertical d'un autre fil."""
        y, x0, x1 = a[1], min(a[0], b[0]), max(a[0], b[0])
        xs = set()
        for o in (self.wires or []):
            if o is self.wire:
                continue
            op = o.pts
            for i in range(len(op) - 1):
                c, d = op[i], op[i + 1]
                if c[0] != d[0]:
                    continue
                cx = c[0]
                if x0 + self.HOP < cx < x1 - self.HOP and min(c[1], d[1]) < y < max(c[1], d[1]):
                    xs.add(cx)
        xs = sorted(xs)
        # deux ponts qui se chevaucheraient : on garde le premier
        out = []
        for x in xs:
            if not out or x - out[-1] > 2 * self.HOP + 1:
                out.append(x)
        return out

    def refresh(self):
        self.prepareGeometryChange()
        path = QPainterPath()
        pts = self.wire.pts
        path.moveTo(*pts[0])
        r = self.HOP
        for a, q in zip(pts, pts[1:]):
            if a[1] == q[1] and a[0] != q[0]:
                right = q[0] > a[0]
                xs = self.crossings(a, q)
                for cx in (xs if right else reversed(xs)):
                    path.lineTo(cx + (-r if right else r), a[1])
                    path.arcTo(QRectF(cx - r, a[1] - r, 2 * r, 2 * r), 180 if right else 0, -180 if right else 180)
            path.lineTo(*q)
        self.path = path
        st = QPainterPathStroker()
        st.setWidth(9)
        self.hit = st.createStroke(path)
        self.rect = path.boundingRect().adjusted(-12, -12, 30, 12)

    def boundingRect(self):
        return self.rect

    def shape(self):
        return self.hit

    def paint(self, p, opt, widget=None):
        w, win = self.wire, self.win
        sim = win.sim
        p.setRenderHint(QPainter.Antialiasing)
        width, color, pe = 1.5, QColor("#111111"), False
        if sim:
            info = sim.wire_info.get(w.id)
            if info:
                labs = info["labels"]
                phases = [l for l in labs if l in PHASE_LABELS]
                energized = bool(labs - {"PE"}) or info["v"] > 30
                if info["fault"] or len(phases) > 1 or (phases and ("N" in labs or "PE" in labs)):
                    color = QColor("#FF1E1E") if win.blink else QColor("#8B0000")
                    width = 4
                elif len(labs) == 1 or labs == {"N", "PE"}:
                    lab = next(iter(labs)) if len(labs) == 1 else "N"
                    c = SIM_COLORS.get(lab, "#111111")
                    pe = c == "PE"
                    color = QColor("#1E9E3C" if pe else c)
                    width = 2.6
                elif info["v"] > 30:
                    color, width = QColor("#F08C00"), 2.6
                else:
                    color, width = QColor("#B5B5B5"), 1.3
                if not energized and not pe and not info["fault"]:
                    color, width = QColor("#B5B5B5"), 1.3
        else:
            c = WIRE_COLORS.get(w.color)
            if not c:   # pas de couleur choisie : phase identifiée par un appareil 3P+N
                lab = win.wire_phase(w)
                if lab:
                    c = SIM_COLORS.get(lab)
            if c == "PE":
                pe, color = True, QColor("#1E9E3C")
            elif c:
                color = QColor(c)
            if self.isSelected():
                color, width = QColor("#1060D0"), 2.2
        pen = QPen(color, width)
        pen.setCapStyle(Qt.RoundCap)
        pen.setJoinStyle(Qt.RoundJoin)
        p.setPen(pen)
        p.setBrush(Qt.NoBrush)
        p.drawPath(self.path)
        if pe:
            pen2 = QPen(QColor("#F2D600"), width * 0.6, Qt.CustomDashLine)
            pen2.setDashPattern([3, 3])
            p.setPen(pen2)
            p.drawPath(self.path)
        if win.is_flashing(w.id):
            p.setPen(QPen(QColor(255, 30, 30, 160), 6))
            p.drawPath(self.path)
        # courant animé
        if sim:
            info = sim.wire_info.get(w.id)
            if info and info["i"] > 0.003 and not info["fault"]:
                self.draw_dots(p, info, sim.time)
        # numéro de fil
        if w.num and getattr(self, "num_pos", None) is not None:
            f8 = font(8)
            p.setFont(f8)
            p.setPen(QColor("#303030"))
            fm8 = QFontMetricsF(f8)
            nx, ny = self.num_pos
            cx, cy = nx + fm8.horizontalAdvance(w.num) / 2 + 1, ny + fm8.height() / 2 + 1
            if not near_wire(w, cx, cy, 12):
                best = None   # trait de rappel vers le point du fil le plus proche
                for a, b in zip(w.pts, w.pts[1:]):
                    qx = min(max(cx, min(a[0], b[0])), max(a[0], b[0]))
                    qy = min(max(cy, min(a[1], b[1])), max(a[1], b[1]))
                    dd = abs(qx - cx) + abs(qy - cy)
                    if best is None or dd < best[0]:
                        best = (dd, qx, qy)
                p.setPen(QPen(QColor("#8A8A8A"), 0.7, Qt.DotLine))
                p.drawLine(QPointF(cx, cy), QPointF(best[1], best[2]))
                p.setPen(QColor("#303030"))
            p.drawText(QPointF(nx + 1, ny + 1 + fm8.ascent()), w.num)
        elif w.num:
            best, mid = -1, None
            for a, b in zip(w.pts, w.pts[1:]):
                L = abs(a[0] - b[0]) + abs(a[1] - b[1])
                if L > best:
                    best, mid = L, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, a[1] == b[1])
            p.setFont(font(8))
            p.setPen(QColor("#303030"))
            if mid[2]:
                p.drawText(QPointF(mid[0] - 4, mid[1] - 3), w.num)
            else:
                p.drawText(QPointF(mid[0] + 3, mid[1] + 3), w.num)
        if self.isSelected() and not sim:
            p.setPen(QPen(QColor("#1060D0"), 1))
            p.setBrush(QColor("white"))
            for q in w.pts:
                p.drawRect(QRectF(q[0] - 3, q[1] - 3, 6, 6))

    def draw_dots(self, p, info, t):
        pts = self.wire.pts
        segs, total = [], 0.0
        for a, b in zip(pts, pts[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            segs.append((a, b, L, total))
            total += L
        if total < 1:
            return
        spacing = 18
        mag, ic = info["i"], info.get("ic", complex(info["i"] * info["dir"]))
        sign = -1 if self.win.show_electrons else 1   # électrons : sens inverse du courant conventionnel
        if info.get("dc"):
            # courant continu : flux régulier, du + vers le − (ou du − vers le + pour les électrons)
            d0 = 1 if (ic.real if abs(ic.real) >= abs(ic.imag) else ic.imag) >= 0 else -1
            speed = 18 + 30 * math.log10(1 + mag * 10)
            off = (t * speed * d0 * sign) % spacing
            p.setPen(QPen(QColor("#0B4F6C"), 0.8))
            p.setBrush(QColor("#38C6F4"))
        else:
            # courant alternatif : va-et-vient sur place, 50 Hz montrés au ralenti (1 aller-retour par seconde).
            # Déplacement = intégrale du courant : sin(ωt + φ), φ = phase du courant dans ce fil
            # (les trois phases L1, L2, L3 sont donc décalées d'un tiers de période).
            amp = min(spacing * 0.42, 2.5 + 3 * math.log10(1 + mag * 10))
            off = spacing / 2 + sign * amp * math.sin(2 * math.pi * AC_VIS_HZ * t + cmath.phase(ic))
            p.setPen(QPen(QColor("#5A4500"), 0.8))
            p.setBrush(QColor("#FFD60A"))
        d = off
        r = 2.4 if mag < 5 else 3.2
        while d < total:
            for a, b, L, s0 in segs:
                if s0 <= d <= s0 + L and L > 0:
                    f = (d - s0) / L
                    p.drawEllipse(QPointF(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f), r, r)
                    break
            d += spacing


def wire_num_rect(w):
    """Rectangle occupé par le numéro d'un fil (coordonnées de la page), ou None."""
    if not w.num or len(w.pts) < 2:
        return None
    best, mid = -1, None
    for a, b in zip(w.pts, w.pts[1:]):
        L = abs(a[0] - b[0]) + abs(a[1] - b[1])
        if L > best:
            best, mid = L, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, a[1] == b[1])
    fm = QFontMetricsF(font(8))
    tw = fm.horizontalAdvance(w.num)
    x, base = (mid[0] - 4, mid[1] - 3) if mid[2] else (mid[0] + 3, mid[1] + 3)
    return (x - 1, base - fm.ascent() - 1, x + tw + 1, base + fm.descent() + 1)


def wire_num_cands(w):
    """Positions possibles (coin haut-gauche) du numéro, le long du fil, de part et d'autre ; la place
    habituelle d'abord."""
    r = wire_num_rect(w)
    if r is None:
        return []
    tw, th = r[2] - r[0], r[3] - r[1]
    out = [(r[0], r[1])]
    for a, b in zip(w.pts, w.pts[1:]):
        if a[1] == b[1]:
            lo, hi = min(a[0], b[0]) + 2, max(a[0], b[0]) - tw - 2
            x = lo
            while x <= hi:
                out += [(x, a[1] - th - 1), (x, a[1] + 1)]
                x += 6
        elif a[0] == b[0]:
            lo, hi = min(a[1], b[1]) + 2, max(a[1], b[1]) - th - 2
            y = lo
            while y <= hi:
                out += [(a[0] + 3, y), (a[0] - tw - 3, y)]
                y += 6
    # fil trop court : à proximité, relié au fil par un trait de rappel
    mx, my = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
    for d in range(8, 81, 4):
        for dx, dy in ((0, -1), (0, 1), (1, 0), (-1, 0), (1, -1), (-1, -1), (1, 1), (-1, 1)):
            out.append((mx + dx * d - tw / 2, my + dy * d - th / 2))
    return out


def near_wire(w, x, y, tol):
    for a, b in zip(w.pts, w.pts[1:]):
        x0, x1 = sorted((a[0], b[0]))
        y0, y1 = sorted((a[1], b[1]))
        if x0 - tol <= x <= x1 + tol and y0 - tol <= y <= y1 + tol:
            return True
    return False


BADGE_KINDS = ("breaker", "rcd", "fuse", "thermal", "coil", "psu", "transfo")


class NoteItem(QGraphicsItem):
    def __init__(self, win, note):
        super().__init__()
        self.win, self.note = win, note
        self.setFlag(QGraphicsItem.ItemIsSelectable)
        self.setZValue(3)
        self.setPos(note.x, note.y)
        self.layout()

    def layout(self):
        self.prepareGeometryChange()
        f = font(int(self.note.size))
        fm = QFontMetricsF(f)
        lines = self.note.text.split("\n") or [""]
        w = max(fm.horizontalAdvance(l) for l in lines)
        self.f, self.lines = f, lines
        self.base_rect = QRectF(-2, -fm.ascent() - 2, w + 4, fm.height() * len(lines) + 4)
        self.off = QPointF(0, 0)
        self.rect = QRectF(self.base_rect)

    def set_offset(self, dx, dy):
        """Décale l'affichage du texte pour qu'il ne chevauche rien (trait de rappel vers sa place d'origine)."""
        self.prepareGeometryChange()
        self.off = QPointF(dx, dy)
        self.rect = self.base_rect.translated(self.off)

    def boundingRect(self):
        return self.rect.united(self.base_rect).adjusted(-2, -2, 2, 2)

    def shape(self):
        path = QPainterPath()
        path.addRect(self.rect)
        return path

    def paint(self, p, opt, widget=None):
        if abs(self.off.x()) + abs(self.off.y()) > 14:
            r = self.rect
            p.setPen(QPen(QColor("#8A8A8A"), 0.7, Qt.DotLine))
            ax, ay = self.base_rect.left() + 2, self.base_rect.center().y()
            qx, qy = min(max(ax, r.left()), r.right()), min(max(ay, r.top()), r.bottom())
            p.drawLine(QPointF(ax, ay), QPointF(qx, qy))
            p.setPen(Qt.NoPen); p.setBrush(QColor("#8A8A8A"))
            p.drawEllipse(QPointF(ax, ay), 1.2, 1.2)
        p.translate(self.off)
        p.setFont(self.f)
        p.setPen(QColor("#1060D0") if self.isSelected() else QColor("#202020"))
        fm = QFontMetricsF(self.f)
        for i, l in enumerate(self.lines):
            p.drawText(QPointF(0, i * fm.height()), l)
        if self.isSelected():
            p.setPen(QPen(QColor("#1060D0"), 0.8, Qt.DashLine))
            p.drawRect(self.base_rect)


class GhostItem(QGraphicsItem):
    """Aperçu du symbole à placer."""

    def __init__(self, sym_id):
        super().__init__()
        self.el = M.Element(-1, sym_id, 0, 0)
        self.setZValue(10)
        self.setOpacity(0.55)

    def boundingRect(self):
        x0, y0, x1, y1 = M.element_bbox(self.el)
        return QRectF(x0 - self.el.x - 5, y0 - self.el.y - 5, x1 - x0 + 10, y1 - y0 + 10)

    def set_rot(self, rot, mirror):
        self.prepareGeometryChange()
        self.el.rot, self.el.mirror = rot, mirror

    def paint(self, p, opt, widget=None):
        s = self.el.symbol()
        if not s:
            return
        p.setRenderHint(QPainter.Antialiasing)
        p.setTransform(sym_transform(self.el), True)
        draw_prims(p, s["g"], rest_states(s), "#1060D0", 1.4)


# ---------------------------------------------------------------- scène d'un folio

class FolioScene(QGraphicsScene):
    def __init__(self, win, fi):
        super().__init__()
        self.win, self.fi = win, fi
        self.export_mode = False
        self.preview = None   # tracé du fil en cours
        self.setSceneRect(-300, -300, M.FOLIO_W + 600, M.FOLIO_H + 600)
        self.setItemIndexMethod(QGraphicsScene.NoIndex)

    @property
    def folio(self):
        return self.win.project.folios[self.fi]

    def sync(self):
        """Recrée tous les éléments graphiques à partir du modèle (sélection conservée)."""
        sel = {self.obj_id(it) for it in self.selectedItems()}
        for it in list(self.items()):
            if not isinstance(it, GhostItem):
                self.removeItem(it)
        f = self.folio
        for e in f.elements:
            self.addItem(ElementItem(self.win, e))
        for w in f.wires:
            if len(w.pts) >= 2:
                self.addItem(WireItem(self.win, w, f.wires))
        for n in f.notes:
            self.addItem(NoteItem(self.win, n))
        self.layout_texts()
        for it in self.items():
            if self.obj_id(it) in sel:
                it.setSelected(True)

    def layout_texts(self):
        """Aucun texte ne se chevauche : chaque bloc de texte est placé dans un endroit libre."""
        f = self.folio
        els = [it for it in self.items() if isinstance(it, ElementItem)]
        key = (tuple((it.el.id, it.el.x, it.el.y, it.el.rot, it.el.mirror, tuple(l[0] for l in it.lines)) for it in els),
               tuple((w.id, w.num, tuple(map(tuple, w.pts))) for w in f.wires),
               tuple((n.id, n.x, n.y, n.text, n.size) for n in f.notes))
        cache = getattr(self, "_tl_cache", None)
        if cache and cache[0] == key:
            pos = cache[1]
        else:
            obstacles, blocks, wires = [], [], []
            rects = [it.mapToScene(it.body).boundingRect() for it in els]
            for k, b in enumerate(rects):
                # un coffret / cadre qui contient d'autres appareils n'est pas un obstacle pour leurs textes
                if any(j != k and b.contains(o) for j, o in enumerate(rects)):
                    continue
                obstacles.append((b.left() - 2, b.top() - 2, b.right() + 2, b.bottom() + 2))
            for it in els:
                b = it.mapToScene(it.body).boundingRect()
                own = None
                s = it.el.symbol()
                if s and s["kind"] in BADGE_KINDS:   # place des étiquettes de simulation sous le symbole
                    own = len(obstacles)
                    obstacles.append((b.left() - 2, b.bottom() + 2, b.left() + 62, b.bottom() + 22))
                w, h = it.text_size()
                blocks.append((it.el.id, (b.left(), b.top(), b.right(), b.bottom()), w, h, own))
            for w in f.wires:
                r = wire_num_rect(w)
                if r:
                    blocks.append((("num", w.id), r, r[2] - r[0], r[3] - r[1], None, "cands", wire_num_cands(w)))
                for a, b in zip(w.pts, w.pts[1:]):
                    wires.append((min(a[0], b[0]) - 1, min(a[1], b[1]) - 1, max(a[0], b[0]) + 1, max(a[1], b[1]) + 1))
            for it in els:
                obstacles.extend(it.inner_text_rects())
            for it in self.items():
                if isinstance(it, NoteItem):
                    r = it.mapToScene(it.base_rect).boundingRect()
                    blocks.append((("note", it.note.id), (r.left(), r.top(), r.right(), r.bottom()),
                                   r.width(), r.height(), None, "free"))
            pos = TL.place(blocks, obstacles, wires, TL.page_rect())
            self._tl_cache = (key, pos)
        for it in els:
            if it.el.id in pos and it.lines:
                it.set_text_pos(*pos[it.el.id])
        for it in self.items():
            if isinstance(it, WireItem):
                it.num_pos = pos.get(("num", it.wire.id))
                if it.num_pos is not None:
                    it.prepareGeometryChange()
                    it.rect = it.rect.united(QRectF(it.num_pos[0] - 90, it.num_pos[1] - 90, 200, 190))
            if isinstance(it, NoteItem) and ("note", it.note.id) in pos:
                x, y = pos[("note", it.note.id)]
                r = it.mapToScene(it.base_rect).boundingRect()
                it.set_offset(x - r.left(), y - r.top())

    @staticmethod
    def obj_id(it):
        if isinstance(it, ElementItem):
            return it.el.id
        if isinstance(it, WireItem):
            return it.wire.id
        if isinstance(it, NoteItem):
            return it.note.id
        return None

    def item_for(self, oid):
        for it in self.items():
            if self.obj_id(it) == oid:
                return it
        return None

    def drawBackground(self, p, rect):
        p.fillRect(rect, QColor("#8E949C"))
        page = QRectF(0, 0, M.FOLIO_W, M.FOLIO_H)
        p.fillRect(page, Qt.white)
        if not self.export_mode:
            zoom = p.worldTransform().m11()
            step = 10 if zoom >= 0.8 else 50
            r = rect.intersected(page)
            x0, y0 = int(r.left() // step) * step, int(r.top() // step) * step
            p.setPen(QPen(QColor("#B8BEC6"), 0))
            pts = []
            y = y0
            while y <= r.bottom():
                x = x0
                while x <= r.right():
                    pts.append(QPointF(x, y))
                    x += step
                y += step
            if len(pts) < 200000:
                p.drawPoints(QPolygonF(pts))
        draw_frame(p, self.win.project, self.fi)

    def drawForeground(self, p, rect):
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#111111"))
        for x, y in self.win.conn.junctions(self.fi) if self.win.conn else []:
            p.drawEllipse(QPointF(x, y), 3.2, 3.2)
        if self.preview and len(self.preview) >= 2:
            pen = QPen(QColor("#1060D0"), 1.8, Qt.DashLine)
            p.setPen(pen)
            p.setBrush(Qt.NoBrush)
            p.drawPolyline(QPolygonF([QPointF(*q) for q in self.preview]))
        if self.win.sim:
            self.win.meas.draw(p, self.fi)
        snap = self.win.snap_hint
        if snap and snap[0] == self.fi:
            p.setPen(QPen(QColor("#E07000"), 1.5))
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(QPointF(snap[1], snap[2]), 6, 6)


def draw_frame(p, project, fi):
    W, H, m, ch = M.FOLIO_W, M.FOLIO_H, M.MARGIN, M.CART_H
    p.setRenderHint(QPainter.Antialiasing, False)
    p.setPen(QPen(Qt.black, 1.6))
    p.setBrush(Qt.NoBrush)
    p.drawRect(QRectF(m, m, W - 2 * m, H - 2 * m))
    cw = (W - 2 * m) / M.NCOLS
    rh = (H - 2 * m - ch) / M.NROWS
    p.setPen(QPen(QColor("#404040"), 0.8))
    p.setFont(font(9))
    for i in range(M.NCOLS):
        x = m + i * cw
        p.drawLine(QPointF(x, m), QPointF(x, m + 12))
        p.drawText(QRectF(x, m, cw, 12), Qt.AlignCenter, str(i + 1))
    p.drawLine(QPointF(m, m + 12), QPointF(W - m, m + 12))
    for j in range(M.NROWS):
        y = m + j * rh
        p.drawLine(QPointF(m, y), QPointF(m + 12, y))
        p.drawText(QRectF(m, y, 12, rh), Qt.AlignCenter, chr(65 + j))
    p.drawLine(QPointF(m + 12, m), QPointF(m + 12, H - m - ch))
    # cartouche
    y0 = H - m - ch
    p.setPen(QPen(Qt.black, 1.4))
    p.drawLine(QPointF(m, y0), QPointF(W - m, y0))
    f = project.folios[fi]
    cells = [(tr("Projet"), project.title, 0.30, 16), (tr("Folio"), f.title, 0.26, 14),
             (tr("Auteur / société"), " / ".join(x for x in (project.author, project.company) if x), 0.18, 10),
             (tr("Date"), f.date, 0.09, 10), (tr("Indice"), f.indice, 0.06, 12),
             (tr("Folio n°"), f"{fi + 1} / {len(project.folios)}", 0.11, 14)]
    x = m
    total = W - 2 * m
    for cap, val, frac, size in cells:
        w = total * frac
        p.setPen(QPen(Qt.black, 1))
        p.drawLine(QPointF(x, y0), QPointF(x, H - m))
        p.setFont(font(8))
        p.setPen(QColor("#666666"))
        p.drawText(QRectF(x + 5, y0 + 3, w - 10, 12), Qt.AlignLeft, cap)
        p.setFont(font(size, True))
        p.setPen(Qt.black)
        p.drawText(QRectF(x + 5, y0 + 16, w - 10, ch - 18), Qt.AlignVCenter | Qt.AlignLeft | Qt.TextWordWrap, val)
        x += w
    p.setRenderHint(QPainter.Antialiasing, True)


# ---------------------------------------------------------------- vue et outils

adjust_end = M.adjust_end


class FolioView(QGraphicsView):
    def __init__(self, win, scene):
        super().__init__(scene)
        self.win = win
        self.setRenderHints(QPainter.Antialiasing | QPainter.TextAntialiasing)
        self.setViewportUpdateMode(QGraphicsView.FullViewportUpdate)
        self.setTransformationAnchor(QGraphicsView.AnchorUnderMouse)
        self.setDragMode(QGraphicsView.RubberBandDrag)
        self.setAcceptDrops(True)
        self.setMouseTracking(True)
        self.viewport().setMouseTracking(True)
        self.drag = None
        self.wpts = None
        self.wdir = "h"
        self.pan = None
        self.sim_pressed = None
        self.ghost = None
        self.fitted = False

    # ---- utilitaires
    def fit(self):
        self.fitInView(QRectF(0, 0, M.FOLIO_W, M.FOLIO_H).marginsAdded(QMarginsF(20, 20, 20, 20)), Qt.KeepAspectRatio)

    def showEvent(self, e):
        super().showEvent(e)
        if not self.fitted:
            self.fitted = True
            QTimer.singleShot(0, self.fit)

    def snap_point(self, sp, wires=True):
        """Accroche au point de connexion le plus proche (borne, extrémité ou fil), sinon à la grille."""
        sc = self.scene()
        tol = min(8, max(3, 9 / self.transform().m11()))
        best, bd = None, tol
        for e in sc.folio.elements:
            for name, x, y, d in M.pins(e):
                dd = math.hypot(x - sp.x(), y - sp.y())
                if dd < bd:
                    best, bd = ("pin", x, y, d), dd
        if wires and not best:
            for w in sc.folio.wires:
                for q in (w.pts[0], w.pts[-1]):
                    dd = math.hypot(q[0] - sp.x(), q[1] - sp.y())
                    if dd < bd:
                        best, bd = ("end", q[0], q[1], None), dd
        if best:
            return best
        x, y = M.snap(sp.x()), M.snap(sp.y())
        if wires:
            for w in sc.folio.wires:
                if [x, y] in w.pts[1:-1]:
                    return ("wire", x, y, None)
                for a, b in zip(w.pts, w.pts[1:]):
                    if M.on_segment([x, y], a, b):
                        return ("wire", x, y, None)
        return ("grid", x, y, None)

    def wheelEvent(self, e):
        k = 1.18 if e.angleDelta().y() > 0 else 1 / 1.18
        z = self.transform().m11() * k
        if 0.08 < z < 12:
            self.scale(k, k)

    # ---- souris
    def mousePressEvent(self, e):
        win = self.win
        sp = self.mapToScene(e.pos())
        if e.button() == Qt.MiddleButton:
            self.pan = e.pos()
            self.setCursor(Qt.ClosedHandCursor)
            return
        if win.mode == "sim":
            if e.button() == Qt.LeftButton and win.meas.active:
                pr = win.meas.probe_at(self.scene().fi, sp)
                if pr:
                    win.meas.click(pr)
                    return
            it = self.element_at(e.pos())
            if e.button() == Qt.LeftButton and it and win.sim.clickable(it.el.id):
                mode = win.sim.clickable(it.el.id)
                if mode == "momentary":
                    win.sim.actuate(it.el.id, "press")
                    self.sim_pressed = it.el.id
                else:
                    win.sim.actuate(it.el.id, "click")
                win.after_sim_action()
                return
            self.pan = e.pos()
            self.setCursor(Qt.ClosedHandCursor)
            return
        if win.mode == "place":
            if e.button() == Qt.LeftButton:
                win.place_symbol(self.scene(), sp)
            else:
                win.set_mode("select")
            return
        if win.mode == "text":
            if e.button() == Qt.LeftButton:
                win.add_note(self.scene(), sp)
            win.set_mode("select")
            return
        if win.mode == "wire":
            self.wire_press(e, sp)
            return
        # sélection
        if e.button() != Qt.LeftButton:
            return super().mousePressEvent(e)
        it = self.itemAt(e.pos())
        if isinstance(it, (ElementItem, NoteItem, WireItem)):
            sc = self.scene()
            if e.modifiers() & Qt.ControlModifier:
                it.setSelected(not it.isSelected())
                return
            if not it.isSelected():
                sc.clearSelection()
                it.setSelected(True)
            start = QPointF(M.snap(sp.x()), M.snap(sp.y()))
            if isinstance(it, WireItem) and len([x for x in sc.selectedItems()]) == 1:
                self.drag = self.wire_drag(it, sp)
            else:
                self.drag = self.move_drag(start)
            return
        super().mousePressEvent(e)

    def mouseMoveEvent(self, e):
        win = self.win
        sp = self.mapToScene(e.pos())
        win.show_pos(sp)
        if self.pan is not None:
            d = e.pos() - self.pan
            self.pan = e.pos()
            self.horizontalScrollBar().setValue(self.horizontalScrollBar().value() - d.x())
            self.verticalScrollBar().setValue(self.verticalScrollBar().value() - d.y())
            return
        if win.mode == "sim":
            if win.meas.chk_tip.isChecked():
                pr = win.meas.probe_at(self.scene().fi, sp)
                if pr:
                    QToolTip.showText(e.globalPos(), win.meas.tip_text(pr), self)
                else:
                    QToolTip.hideText()
            it = self.element_at(e.pos())
            hid = it.el.id if it and win.sim.clickable(it.el.id) else None
            if hid != win.hover_id:
                win.hover_id = hid
                self.setCursor(Qt.PointingHandCursor if hid else Qt.ArrowCursor)
            return
        if win.mode == "place":
            if self.ghost is None or self.ghost.scene() is not self.scene():
                self.ghost = win.ghost
                if self.ghost.scene() is not self.scene():
                    if self.ghost.scene():
                        self.ghost.scene().removeItem(self.ghost)
                    self.scene().addItem(self.ghost)
            x, y = win.free_spot(self.scene().folio, self.ghost.el, M.snap(sp.x()), M.snap(sp.y()))
            self.ghost.setPos(x, y)
            return
        if win.mode == "wire":
            self.wire_move(sp)
            return
        if self.drag:
            self.drag(sp)
            return
        super().mouseMoveEvent(e)

    def mouseReleaseEvent(self, e):
        win = self.win
        if self.pan is not None:
            self.pan = None
            self.setCursor(Qt.ArrowCursor)
            return
        if win.mode == "sim":
            if self.sim_pressed:
                win.sim.actuate(self.sim_pressed, "release")
                self.sim_pressed = None
                win.after_sim_action()
            return
        if self.drag:
            done = self.drag(None)
            self.drag = None
            if done:
                win.commit()
            return
        super().mouseReleaseEvent(e)

    def mouseDoubleClickEvent(self, e):
        win = self.win
        if win.mode != "wire" and self.goto_xref(self.mapToScene(e.pos())):
            return
        if win.mode == "wire" and self.wpts:
            self.wire_finish()
            return
        if win.mode == "select":
            it = self.itemAt(e.pos())
            if it:
                win.right_tabs.setCurrentWidget(win.props)
                win.props_dock.raise_()
                win.props.focus_first()
            return
        super().mouseDoubleClickEvent(e)

    def goto_xref(self, sp):
        """Double-clic sur une référence de folio (« /3.B2 ») ou sur un renvoi : aller au folio visé."""
        win = self.win
        best = None   # (distance, cible) : la ligne de texte la plus proche gagne (textes serrés ou superposés)
        for it in self.scene().items(sp):
            if not isinstance(it, ElementItem):
                continue
            targets = win.xref_go.get(it.el.id, [])
            j, dist = it.xref_at(sp, with_dist=True)
            if j is None:
                s = it.el.symbol()
                on_body = it.mapToScene(it.body.adjusted(-3, -3, 3, 3)).boundingRect().contains(sp)
                if s and s["kind"] == "link" and on_body and win.mode != "sim":
                    j, dist = 0, 500.0
            if j is not None and 0 <= j < len(targets) and targets[j] and (best is None or dist < best[0]):
                best = (dist, targets[j])
        if best:
            win.goto_element(*best[1])
            return True
        return False

    def element_at(self, pos):
        for it in self.items(pos):
            if isinstance(it, ElementItem):
                return it
        return None

    # ---- déplacement d'éléments
    def move_drag(self, start):
        sc = self.scene()
        f = sc.folio
        sel = sc.selectedItems()
        els = [it.el for it in sel if isinstance(it, ElementItem)]
        notes = [it.note for it in sel if isinstance(it, NoteItem)]
        selw = {it.wire.id for it in sel if isinstance(it, WireItem)}
        orig = {id(o): (o.x, o.y) for o in els + notes}
        moving = {(x, y) for e in els for _, x, y, _ in M.pins(e)}
        wires = []
        for w in f.wires:
            a, b = tuple(w.pts[0]) in moving, tuple(w.pts[-1]) in moving
            if w.id in selw or (a and b):
                wires.append((w, [q[:] for q in w.pts], "all"))
            elif a or b:
                wires.append((w, [q[:] for q in w.pts], "a" if a else "b"))
        state = {"d": (0, 0), "blocked": False}
        # appareils : jamais de chevauchement (si le schéma en avait déjà, on ne l'aggrave pas)
        base_ov = M.group_overlaps(f, els) if els else 0

        def step(sp):
            if sp is None:
                if state["blocked"]:
                    self.win.status.showMessage(tr("Déplacement limité : les appareils ne peuvent pas se chevaucher "
                                                "(seuls les fils peuvent se croiser)."), 4000)
                if state["d"] == (0, 0):
                    return False
                for w, _, _ in wires:
                    w.pts = M.normalize_pts(w.pts)
                return True
            dx, dy = M.snap(sp.x() - start.x()), M.snap(sp.y() - start.y())
            if (dx, dy) == state["d"]:
                return
            if els:
                cx, cy = state["d"]   # les éléments sont actuellement décalés de (cx, cy)
                if M.group_overlaps(f, els, dx - cx, dy - cy) > base_ov:
                    state["blocked"] = True
                    # on glisse le long de l'obstacle sur un seul axe, sinon on reste à la dernière place libre
                    for tx, ty in ((dx, cy), (cx, dy)):
                        if (tx, ty) != (cx, cy) and M.group_overlaps(f, els, tx - cx, ty - cy) <= base_ov:
                            dx, dy = tx, ty
                            break
                    else:
                        return
            state["d"] = (dx, dy)
            for o in els + notes:
                o.x, o.y = orig[id(o)][0] + dx, orig[id(o)][1] + dy
            for w, op, mode in wires:
                if mode == "all":
                    w.pts = [[q[0] + dx, q[1] + dy] for q in op]
                else:
                    q = op[0] if mode == "a" else op[-1]
                    w.pts = adjust_end(op, mode, q[0] + dx, q[1] + dy)
            for it in sc.items():
                if isinstance(it, (ElementItem, NoteItem)):
                    o = it.el if isinstance(it, ElementItem) else it.note
                    if (o.x, o.y) != (it.pos().x(), it.pos().y()):
                        it.setPos(o.x, o.y)
                elif isinstance(it, WireItem):
                    it.refresh()
            sc.update()
        return step

    # ---- modification d'un fil (segment ou extrémité)
    def wire_drag(self, item, sp):
        sc = self.scene()
        w = item.wire
        op = [q[:] for q in w.pts]
        tol = min(12, max(4, 8 / self.transform().m11()))
        end = None
        if math.hypot(op[0][0] - sp.x(), op[0][1] - sp.y()) < tol:
            end = "a"
        elif math.hypot(op[-1][0] - sp.x(), op[-1][1] - sp.y()) < tol:
            end = "b"
        seg, bd = 0, 1e9
        for i, (a, b) in enumerate(zip(op, op[1:])):
            path = QPainterPath(QPointF(*a))
            path.lineTo(QPointF(*b))
            d = self.dist_seg(sp, a, b)
            if d < bd:
                seg, bd = i, d
        start = QPointF(M.snap(sp.x()), M.snap(sp.y()))
        state = {"moved": False}

        def step(p):
            if p is None:
                if not state["moved"]:
                    return False
                w.pts = M.normalize_pts(w.pts)
                if end:
                    q = w.pts[0] if end == "a" else w.pts[-1]
                    M.split_wires_at(self.win.project, sc.folio, q, exclude=w)
                M.clean_wires(sc.folio)
                return True
            dx, dy = M.snap(p.x() - start.x()), M.snap(p.y() - start.y())
            if (dx, dy) == (0, 0) and not state["moved"]:
                return
            state["moved"] = True
            if end:
                snapped = self.snap_point(p)
                q = op[0] if end == "a" else op[-1]
                w.pts = adjust_end(op, end, snapped[1], snapped[2])
                self.win.snap_hint = (sc.fi, snapped[1], snapped[2]) if snapped[0] != "grid" else None
            else:
                pts = [q[:] for q in op]
                i = seg
                if i == 0:
                    pts.insert(0, pts[0][:])
                    i = 1
                if i + 1 == len(pts) - 1:
                    pts.append(pts[-1][:])
                a, b = pts[i], pts[i + 1]
                if a[1] == b[1]:
                    a[1] += dy; b[1] += dy
                elif a[0] == b[0]:
                    a[0] += dx; b[0] += dx
                w.pts = pts
            for it in sc.items():
                if isinstance(it, WireItem):
                    it.refresh()
            sc.update()
        return step

    @staticmethod
    def dist_seg(p, a, b):
        ax, ay, bx, by = a[0], a[1], b[0], b[1]
        L = (bx - ax) ** 2 + (by - ay) ** 2
        t = 0 if L == 0 else max(0, min(1, ((p.x() - ax) * (bx - ax) + (p.y() - ay) * (by - ay)) / L))
        return math.hypot(p.x() - (ax + t * (bx - ax)), p.y() - (ay + t * (by - ay)))

    # ---- outil fil
    def wire_press(self, e, sp):
        if e.button() == Qt.RightButton:
            if self.wpts and len(self.wpts) >= 2:
                self.wire_finish()
            else:
                self.wire_cancel()
            return
        if e.button() != Qt.LeftButton:
            return
        kind, x, y, d = self.snap_point(sp)
        if self.wpts is None:
            self.wpts = [[x, y]]
            self.wdir = "v" if (d and d[0] == 0) else "h"
            return
        last = self.wpts[-1]
        if [x, y] == last:
            return
        self.wpts += M.route(last, [x, y], self.wdir)
        a, b = self.wpts[-2], self.wpts[-1]
        self.wdir = "v" if a[1] == b[1] else "h"
        if kind in ("pin", "end", "wire"):
            self.wire_finish()
        else:
            self.scene().preview = list(self.wpts)
            self.scene().update()

    def wire_move(self, sp):
        snapped = self.snap_point(sp)
        self.win.snap_hint = (self.scene().fi, snapped[1], snapped[2]) if snapped[0] != "grid" else None
        if self.wpts:
            self.scene().preview = self.wpts + M.route(self.wpts[-1], [snapped[1], snapped[2]], self.wdir)
        self.scene().update()

    def wire_finish(self):
        pts = M.normalize_pts(self.wpts or [])
        self.wire_cancel()
        if len(pts) < 2:
            return
        self.win.add_wire(self.scene(), pts)

    def wire_cancel(self):
        self.wpts = None
        if self.scene():
            self.scene().preview = None
            self.scene().update()

    # ---- glisser-déposer depuis la bibliothèque
    def dragEnterEvent(self, e):
        if e.mimeData().hasFormat(MIME) and self.win.mode != "sim":
            e.acceptProposedAction()

    def dragMoveEvent(self, e):
        if e.mimeData().hasFormat(MIME):
            e.acceptProposedAction()

    def dropEvent(self, e):
        sid = bytes(e.mimeData().data(MIME)).decode()
        self.win.start_place(sid)
        self.win.place_symbol(self.scene(), self.mapToScene(e.pos()))
        self.win.set_mode("select")
        e.acceptProposedAction()

    def keyPressEvent(self, e):
        win = self.win
        k = e.key()
        if k == Qt.Key_Escape:
            if self.wpts:
                self.wire_cancel()
            win.set_mode("select" if win.mode != "sim" else "sim")
            self.scene().clearSelection()
            return
        if win.mode == "sim":
            return super().keyPressEvent(e)
        if e.modifiers() & (Qt.ControlModifier | Qt.AltModifier):
            return super().keyPressEvent(e)
        if k == Qt.Key_R:
            win.rotate_selection()
        elif k == Qt.Key_M:
            win.mirror_selection()
        elif k == Qt.Key_W:
            win.set_mode("wire")
        elif k == Qt.Key_T:
            win.set_mode("text")
        elif k == Qt.Key_S:
            win.set_mode("select")
        elif k == Qt.Key_F:
            self.fit()
        elif k in (Qt.Key_Left, Qt.Key_Right, Qt.Key_Up, Qt.Key_Down):
            d = {Qt.Key_Left: (-10, 0), Qt.Key_Right: (10, 0), Qt.Key_Up: (0, -10), Qt.Key_Down: (0, 10)}[k]
            win.nudge(*d)
        else:
            super().keyPressEvent(e)


# ---------------------------------------------------------------- bibliothèque

class LibraryTree(QTreeWidget):
    def __init__(self, win):
        super().__init__()
        self.win = win
        self.setHeaderHidden(True)
        self.setIconSize(QSize(40, 40))
        self.setDragEnabled(True)
        self.itemClicked.connect(self.clicked)

    def fill(self, filt=""):
        self.clear()
        cats = {}
        filt = filt.lower().strip()
        for sid, s in S.SYMBOLS.items():
            if s.get("imported") or s.get("hidden"):
                continue
            if filt and filt not in tr(s["name"]).lower() and filt not in tr(s.get("cat", "")).lower():
                continue
            cat = cats.get(s["cat"])
            if cat is None:
                cat = QTreeWidgetItem([tr(s["cat"])])
                cat.setFlags(Qt.ItemIsEnabled)
                f = cat.font(0); f.setBold(True); cat.setFont(0, f)
                self.addTopLevelItem(cat)
                cats[s["cat"]] = cat
            it = QTreeWidgetItem([tr(s["name"])])
            it.setIcon(0, symbol_icon(s))
            it.setData(0, Qt.UserRole, sid)
            it.setToolTip(0, tr("{0} — clique puis clique sur le folio, ou fais-le glisser").format(tr(s['name'])))
            cat.addChild(it)
        self.expandAll()

    def clicked(self, it, col):
        sid = it.data(0, Qt.UserRole)
        if sid:
            self.win.start_place(sid)

    def startDrag(self, actions):
        it = self.currentItem()
        sid = it.data(0, Qt.UserRole) if it else None
        if not sid:
            return
        md = QMimeData()
        md.setData(MIME, sid.encode())
        drag = QDrag(self)
        drag.setMimeData(md)
        drag.setPixmap(it.icon(0).pixmap(40, 40))
        drag.exec_(Qt.CopyAction)


# ---------------------------------------------------------------- panneau des propriétés

class FocusTextEdit(QPlainTextEdit):
    """Champ de texte multiligne qui signale la perte du focus."""
    focused_out = pyqtSignal()

    def focusOutEvent(self, e):
        super().focusOutEvent(e)
        self.focused_out.emit()


class PropertyPanel(QScrollArea):
    def __init__(self, win):
        super().__init__()
        self.win = win
        self.setWidgetResizable(True)
        self.first = None
        self.dirty = False
        self.refresh()

    def focus_first(self):
        if self.first:
            self.first.setFocus()
            if isinstance(self.first, QLineEdit):
                self.first.selectAll()

    def note_typing(self, note, text):
        """Frappe dans une note : mise à jour en direct sans reconstruire le panneau (le focus reste dans le champ)."""
        note.text = text
        it = self.win.scene().item_for(note.id) if self.win.scene() else None
        if it:
            it.layout()
            it.update()
        self.dirty = True

    def flush(self):
        """Enregistre la modification en cours (une seule étape d'annulation pour tout le texte tapé)."""
        if self.dirty:
            self.dirty = False
            self.win.commit_later()

    def refresh(self):
        if self.dirty:
            self.flush()
        old = self.takeWidget()
        box = QWidget()
        self.form = QFormLayout(box)
        self.form.setLabelAlignment(Qt.AlignRight)
        self.first = None
        win = self.win
        objs = win.selected_objects()
        if win.mode == "sim":
            self.title(tr("Simulation en cours"))
            self.form.addRow(QLabel(tr("Clique sur les boutons, interrupteurs,\ndisjoncteurs et prises du schéma.\n"
                                    "Clic sur une bobine : forçage.\n\n"
                                    "Points jaunes : alternatif (va-et-vient).\n"
                                    "Points bleus : continu (du + vers le −).\n\n"
                                    "Arrête la simulation (F5) pour modifier.")))
        elif not objs:
            f = win.current_folio()
            self.title(tr("Folio"))
            self.field(tr("Titre"), f.title, lambda v: setattr(f, "title", v))
            self.field(tr("Indice"), f.indice, lambda v: setattr(f, "indice", v))
            self.field(tr("Date"), f.date, lambda v: setattr(f, "date", v))
            self.title(tr("Projet"))
            p = win.project
            self.field(tr("Titre"), p.title, lambda v: setattr(p, "title", v))
            self.field(tr("Auteur"), p.author, lambda v: setattr(p, "author", v))
            self.field(tr("Société"), p.company, lambda v: setattr(p, "company", v))
        elif len(objs) > 1:
            self.title(tr("{0} objets sélectionnés").format(len(objs)))
            if any(k == "element" for k, _ in objs):
                self.rotation_row(None)
            self.form.addRow(QLabel(tr("R : pivoter · M : miroir · Suppr : effacer\nCtrl+C / Ctrl+V : copier-coller")))
        else:
            kind, o = objs[0]
            if kind == "element":
                self.element_fields(o)
            elif kind == "wire":
                self.title(tr("Fil"))
                self.field(tr("Numéro"), o.num, lambda v: setattr(o, "num", v))
                self.field(tr("Couleur"), o.color, lambda v: setattr(o, "color", v), list(WIRE_COLORS), False)
                self.field(tr("Section (mm²)"), o.section, lambda v: setattr(o, "section", v.replace(",", ".")),
                           ["", "0.75", "1", "1.5", "2.5", "4", "6", "10", "16", "25"])
            elif kind == "note":
                self.title(tr("Texte"))
                ed = FocusTextEdit(o.text)
                ed.setFixedHeight(80)
                ed.textChanged.connect(lambda ed=ed, o=o: self.note_typing(o, ed.toPlainText()))
                ed.focused_out.connect(self.flush)
                self.form.addRow(tr("Texte"), ed)
                self.first = ed
                self.field(tr("Taille"), str(o.size), lambda v: setattr(o, "size", int(v) if v.isdigit() else o.size),
                           ["8", "10", "12", "14", "18", "24", "32"])
        self.setWidget(box)
        if old:
            old.deleteLater()

    def rotation_row(self, e):
        """Boutons de rotation de l'objet sélectionné (±90°)."""
        win = self.win
        row = QWidget()
        lay = QHBoxLayout(row)
        lay.setContentsMargins(0, 0, 0, 0)
        b_left, b_right = QPushButton("⟲"), QPushButton("⟳")
        for b in (b_left, b_right):
            b.setFixedWidth(36)
        b_left.setToolTip(tr("Tourner l'objet de 90° dans le sens antihoraire"))
        b_right.setToolTip(tr("Tourner l'objet de 90° dans le sens horaire (raccourci : R)"))
        b_left.clicked.connect(lambda: win.transform_selection(lambda x: setattr(x, "rot", (x.rot - 90) % 360)))
        b_right.clicked.connect(lambda: win.transform_selection(lambda x: setattr(x, "rot", (x.rot + 90) % 360)))
        lay.addWidget(b_left)
        if e is not None:
            lab = QLabel(f"{e.rot}°")
            lab.setToolTip(tr("Rotation actuelle"))
            lab.setAlignment(Qt.AlignCenter)
            lab.setMinimumWidth(36)
            lay.addWidget(lab)
        lay.addWidget(b_right)
        lay.addStretch(1)
        self.form.addRow(tr("Rotation"), row)

    def title(self, t):
        l = QLabel(t)
        f = l.font(); f.setBold(True); f.setPointSize(f.pointSize() + 1)
        l.setFont(f)
        l.setContentsMargins(0, 8, 0, 2)
        self.form.addRow(l)

    def set_later(self, fn):
        fn()
        self.win.commit_later()

    def field(self, label, value, setter, choices=None, editable=True):
        value = "" if value is None else str(value)
        if choices is not None:
            w = QComboBox()
            w.setEditable(editable)
            shown = {tr(str(c)): str(c) for c in choices}   # texte affiché -> valeur enregistrée
            back = lambda t: shown.get(t, t)
            w.addItems(list(shown))
            w.setCurrentText(tr(value) if value in shown.values() else value)
            if editable:
                w.lineEdit().editingFinished.connect(lambda: self.apply(setter, back(w.currentText()), value))
                w.activated[str].connect(lambda t: self.apply(setter, back(t), value))
            else:
                w.currentTextChanged.connect(lambda t: self.apply(setter, back(t), value))
        else:
            w = QLineEdit(value)
            w.editingFinished.connect(lambda: self.apply(setter, w.text(), value))
        if self.first is None:
            self.first = w
        self.form.addRow(label, w)
        return w

    def apply(self, setter, new, old):
        if new == old:
            return
        setter(new.strip())
        self.win.commit_later()

    def element_fields(self, e):
        win = self.win
        s = e.symbol()
        self.title(tr(s["name"]) if s else e.sym)
        if s and s["kind"] not in ("link", "earth"):
            if s.get("role") == "slave":
                tags = sorted(M.masters(win.project))
                self.field(tr("Commandé par"), e.tag, lambda v: setattr(e, "tag", v.lstrip("-")), tags)
            else:
                def set_tag(v, e=e):
                    v = v.lstrip("-")
                    old = e.tag
                    if s.get("role") == "master" and old:
                        for _, sl in M.slaves_of(win.project, old):
                            sl.tag = v
                    e.tag = v
                self.field(tr("Repère"), e.tag, set_tag)
        self.field(tr("Fonction"), e.label, lambda v: setattr(e, "label", v))
        if s and s["kind"] == "link" and M.link_dir(e):
            def set_dir(v, e=e):
                want = "prev" if v == tr("Folio précédent") else "next"
                if M.link_dir(e) != want:   # même emprise : on inverse le miroir
                    e.sym = "fprec" if want == "prev" else "fsuiv"
                    e.mirror = not e.mirror
            self.field(tr("Sens"), tr("Folio précédent") if M.link_dir(e) == "prev" else tr("Folio suivant"), set_dir,
                       [tr("Folio suivant"), tr("Folio précédent")], editable=False)
        if s:
            for key in s["params"]:
                lab, choices = S.PSPEC.get(key, (key, None))
                lab = tr(lab)
                if key == "nom" and s["kind"] == "link" and M.link_dir(e):
                    # noms des renvois de sens opposé encore sans partenaire (pour les lier)
                    choices = [n for n in M.free_link_names(win.project, M.link_dir(e)) if n != M.link_name(e)]
                    lab = tr("Nom (lie au renvoi de même nom)")
                self.field(lab, e.param(key, ""), lambda v, key=key: e.params.__setitem__(key, v), choices)
        if s and s.get("contactor"):
            ms = M.masters(win.project)
            m = ms.get(e.tag)
            vb = m[1].param("V", "") if m else ""
            info_b = QLabel((tr("Bobine -{0} : {1} V").format(e.tag, vb) if vb else tr("Aucune bobine liée (champ « Commandé par »)")))
            info_b.setStyleSheet("color:#666")
            self.form.addRow(tr("Bobine"), info_b)
        if s and s["kind"] not in ("link", "earth", "borne"):
            self.field(tr("Fabricant"), e.fab, lambda v: setattr(e, "fab", v))
            self.field(tr("Référence"), e.ref, lambda v: setattr(e, "ref", v))
        self.rotation_row(e)
        fi, _ = win.project.find_element(e.id)
        info = QLabel(tr("Position {0} · rotation {1}°").format(M.location(win.project, fi, e.x, e.y), e.rot)
                      + (tr(" · miroir") if e.mirror else ""))
        info.setStyleSheet("color:#666")
        self.form.addRow(info)


# ---------------------------------------------------------------- mesures en simulation

def fmt_v(v):
    return f"{v:.1f} V" if v < 1000 else f"{v / 1000:.2f} kV"


def fmt_i(i):
    return f"{i:.2f} A" if i >= 0.1 else f"{i * 1000:.0f} mA"


def nearest_on_wire(w, x, y):
    """(distance, x, y) du point du fil le plus proche de (x, y)."""
    best = None
    for a, b in zip(w.pts, w.pts[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L2 = dx * dx + dy * dy
        t = 0 if L2 == 0 else max(0.0, min(1.0, ((x - a[0]) * dx + (y - a[1]) * dy) / L2))
        qx, qy = a[0] + t * dx, a[1] + t * dy
        d = math.hypot(x - qx, y - qy)
        if best is None or d < best[0]:
            best = (d, qx, qy)
    return best


class MeasurePanel(QWidget):
    """Onglet « Mesures » : multimètre à pointes, étiquettes de mesure fixées sur le schéma, info-bulle au survol."""

    def __init__(self, win):
        super().__init__()
        self.win = win
        self.probes = [None, None]   # pointe rouge A, pointe noire B
        self.pins = []               # mesures fixées sur le schéma
        lay = QVBoxLayout(self)
        lay.setContentsMargins(8, 8, 8, 8)

        def head(text):
            l = QLabel(text)
            f = l.font(); f.setBold(True); f.setPointSize(f.pointSize() + 1)
            l.setFont(f)
            l.setContentsMargins(0, 8, 0, 2)
            lay.addWidget(l)

        def note(text):
            l = QLabel(text)
            l.setWordWrap(True)
            l.setStyleSheet("color:#666")
            lay.addWidget(l)
            return l

        head(tr("1. Multimètre"))
        self.btn_multi = QPushButton(tr("Multimètre (simulation)"))
        self.btn_multi.setCheckable(True)
        self.btn_multi.setToolTip(tr("Actif : un clic sur un fil ou une borne pose la pointe rouge (A), le clic suivant la pointe noire (B)."))
        self.btn_multi.toggled.connect(self.toggle_multi)
        lay.addWidget(self.btn_multi)
        note(tr("Clique sur un fil ou une borne : pointe rouge (A). Second clic : pointe noire (B). "
                "Un troisième clic recommence."))
        self.lbl_a, self.lbl_b, self.lbl_uab, self.lbl_i = QLabel(), QLabel(), QLabel(), QLabel()
        for l in (self.lbl_a, self.lbl_b, self.lbl_uab, self.lbl_i):
            l.setWordWrap(True)
            lay.addWidget(l)
        row = QHBoxLayout()
        b_clear = QPushButton(tr("Effacer les pointes"))
        b_clear.clicked.connect(self.clear_probes)
        b_pin = QPushButton(tr("Fixer sur le schéma"))
        b_pin.setToolTip(tr("Laisse la mesure affichée sur le schéma ; elle reste à jour pendant la simulation."))
        b_pin.clicked.connect(self.pin_current)
        row.addWidget(b_clear)
        row.addWidget(b_pin)
        lay.addLayout(row)

        head(tr("2. Étiquettes de mesure"))
        self.list = QListWidget()
        self.list.setMaximumHeight(130)
        lay.addWidget(self.list)
        row2 = QHBoxLayout()
        b_del = QPushButton(tr("Retirer"))
        b_del.clicked.connect(self.remove_pin)
        b_all = QPushButton(tr("Tout retirer"))
        b_all.clicked.connect(self.clear_pins)
        row2.addWidget(b_del)
        row2.addWidget(b_all)
        lay.addLayout(row2)

        head(tr("3. Info-bulle"))
        self.chk_tip = QCheckBox(tr("Afficher tension et courant au survol d'un fil ou d'une borne"))
        self.chk_tip.setChecked(True)
        self.chk_tip.setStyleSheet("QCheckBox{spacing:6px}")
        lay.addWidget(self.chk_tip)
        note(tr("Tensions en valeur efficace (V) par rapport à la terre, courants en valeur efficace (A)."))
        lay.addStretch(1)
        self.update_values()

    # ---- état
    @property
    def active(self):
        return self.btn_multi.isChecked() and self.win.mode == "sim"

    def toggle_multi(self, on):
        if self.win.mode == "sim":
            for i in range(self.win.tabs.count()):
                self.win.view(i).viewport().setCursor(Qt.CrossCursor if on else Qt.ArrowCursor)
        self.refresh_scenes()

    def reset(self):
        """Fin de simulation."""
        self.btn_multi.setChecked(False)
        self.probes = [None, None]
        self.update_values()

    def refresh_scenes(self):
        for i in range(self.win.tabs.count()):
            self.win.scene(i).update()

    # ---- recherche d'un point de mesure sous le curseur
    def probe_at(self, fi, sp):
        win = self.win
        conn = win.conn
        if not conn or fi >= len(win.project.folios):
            return None
        folio = win.project.folios[fi]
        for e in folio.elements:
            s = e.symbol()
            if not s:
                continue
            for name, x, y, _ in M.pins(e):
                if math.hypot(sp.x() - x, sp.y() - y) <= 7:
                    wl = conn.key_wires.get((fi, x, y), [])
                    tag = f"-{e.tag}" if e.tag else tr(s["name"])
                    return dict(fi=fi, x=x, y=y, net=conn.pin_net(e.id, name), wire=wl[0] if wl else None,
                                label=f"{tag}:{name}")
        best = None
        for w in folio.wires:
            if len(w.pts) < 2 or w.id not in conn.wire_keys:
                continue
            d, qx, qy = nearest_on_wire(w, sp.x(), sp.y())
            if d <= 5 and (best is None or d < best[0]):
                best = (d, qx, qy, w)
        if best:
            _, qx, qy, w = best
            return dict(fi=fi, x=qx, y=qy, net=conn.net[conn.wire_keys[w.id][0]], wire=w.id,
                        label=tr("Fil {0}").format(w.num if w.num else M.location(win.project, fi, qx, qy)))
        return None

    # ---- valeurs
    def volts(self, pr):
        sim = self.win.sim
        if not sim or not getattr(sim, "sol", None) or pr is None or pr["net"] is None:
            return None
        return sim.sol["V"][pr["net"]]

    def amps(self, pr):
        sim = self.win.sim
        if not sim or pr is None or pr.get("wire") is None:
            return None
        info = sim.wire_info.get(pr["wire"])
        return info["i"] if info else None

    def kind(self, pr):
        sim = self.win.sim
        info = sim.wire_info.get(pr.get("wire")) if sim and pr and pr.get("wire") is not None else None
        return (tr("CC") if info["dc"] else tr("CA")) if info else ""

    def tip_text(self, pr):
        v, i = self.volts(pr), self.amps(pr)
        lines = [pr["label"]]
        if v is not None:
            lines.append(tr("Tension / terre : {0} {1}").format(fmt_v(abs(v)), self.kind(pr)).strip())
        if i is not None:
            lines.append(tr("Courant : {0}").format(fmt_i(i)))
        return "\n".join(lines)

    def pin_text(self, pin):
        if pin["kind"] == "U":
            va, vb = self.volts(pin["a"]), self.volts(pin["b"])
            return fmt_v(abs(va - vb)) if va is not None and vb is not None else "—"
        i = self.amps(pin["a"])
        return fmt_i(i) if i is not None else "—"

    def update_values(self):
        a, b = self.probes
        va, vb = self.volts(a), self.volts(b)
        self.lbl_a.setText(tr("Pointe rouge (A) : {0}").format(
            tr("{0} — {1}").format(a["label"], fmt_v(abs(va))) if a and va is not None else (a["label"] if a else "—")))
        self.lbl_b.setText(tr("Pointe noire (B) : {0}").format(
            tr("{0} — {1}").format(b["label"], fmt_v(abs(vb))) if b and vb is not None else (b["label"] if b else "—")))
        self.lbl_uab.setText(tr("Tension A–B : {0}").format(fmt_v(abs(va - vb)) if va is not None and vb is not None else "—"))
        ia = self.amps(a)
        self.lbl_i.setText(tr("Courant du fil en A : {0}").format(fmt_i(ia) if ia is not None else "—"))
        for k in range(self.list.count()):
            pin = self.pins[k]
            self.list.item(k).setText(self.pin_title(pin) + " : " + self.pin_text(pin))

    def pin_title(self, pin):
        if pin["kind"] == "U":
            return tr("U {0} ↔ {1}").format(pin["a"]["label"], pin["b"]["label"])
        return tr("I {0}").format(pin["a"]["label"])

    # ---- actions
    def click(self, pr):
        if self.probes[0] is None or self.probes[1] is not None:
            self.probes = [pr, None]
        else:
            self.probes[1] = pr
        self.update_values()
        self.refresh_scenes()

    def clear_probes(self):
        self.probes = [None, None]
        self.update_values()
        self.refresh_scenes()

    def pin_current(self):
        a, b = self.probes
        if a and b:
            pin = dict(kind="U", a=a, b=b)
        elif a and a.get("wire") is not None:
            pin = dict(kind="I", a=a)
        else:
            self.win.status.showMessage(tr("Pose d'abord une pointe (clic sur un fil ou une borne en mode multimètre)."), 4000)
            return
        self.pins.append(pin)
        self.list.addItem(QListWidgetItem(""))
        self.update_values()
        self.refresh_scenes()

    def remove_pin(self):
        k = self.list.currentRow()
        if k >= 0:
            del self.pins[k]
            self.list.takeItem(k)
            self.refresh_scenes()

    def clear_pins(self):
        self.pins.clear()
        self.list.clear()
        self.refresh_scenes()

    # ---- dessin sur le folio
    def draw(self, p, fi):
        if not self.win.sim:
            return
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        f = font(9, True)
        p.setFont(f)
        fm = QFontMetricsF(f)
        for pin in self.pins:
            a = pin["a"]
            if a["fi"] != fi:
                continue
            txt = self.pin_text(pin)
            w = fm.horizontalAdvance(txt) + 10
            r = QRectF(a["x"] + 8, a["y"] - 22, w, 16)
            col = QColor("#0A7D28") if pin["kind"] == "U" else QColor("#B05A00")
            p.setPen(QPen(col, 1))
            p.setBrush(QColor(255, 255, 240, 235))
            p.drawRoundedRect(r, 3, 3)
            p.drawText(r, Qt.AlignCenter, txt)
            p.drawLine(QPointF(a["x"], a["y"]), QPointF(r.left(), r.bottom() - 2))
            if pin["kind"] == "U" and pin["b"]["fi"] == fi:
                p.setPen(QPen(col, 1, Qt.DashLine))
                p.drawLine(QPointF(a["x"], a["y"]), QPointF(pin["b"]["x"], pin["b"]["y"]))
        for pr, col, name in ((self.probes[0], "#D00000", "A"), (self.probes[1], "#111111", "B")):
            if pr and pr["fi"] == fi:
                p.setPen(QPen(QColor("white"), 1.2))
                p.setBrush(QColor(col))
                p.drawEllipse(QPointF(pr["x"], pr["y"]), 5.5, 5.5)
                p.setPen(QColor(col))
                p.drawText(QPointF(pr["x"] + 8, pr["y"] - 6), name)
        p.restore()


# ---------------------------------------------------------------- onglets des folios

class SheetTabBar(QTabBar):
    """Barre d'onglets : bouton « + » à droite du dernier onglet, double-clic gauche pour renommer."""
    add_requested = pyqtSignal()
    rename_requested = pyqtSignal(int, str)
    layout_changed = pyqtSignal()
    delete_requested = pyqtSignal(int)

    def __init__(self):
        super().__init__()
        self.setMovable(False)
        self.setExpanding(False)
        self.editor = None

    def tabLayoutChange(self):
        super().tabLayoutChange()
        self.layout_changed.emit()

    def showEvent(self, e):
        super().showEvent(e)
        self.layout_changed.emit()

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.layout_changed.emit()

    def mouseDoubleClickEvent(self, e):
        i = self.tabAt(e.pos())
        if e.button() == Qt.LeftButton and i >= 0:
            self.start_edit(i)
            return
        super().mouseDoubleClickEvent(e)

    def contextMenuEvent(self, e):
        """Clic droit sur un onglet : renommer ou supprimer la feuille."""
        i = self.tabAt(e.pos())
        if i < 0:
            return
        menu = QMenu(self)
        a_ren = menu.addAction(tr("Renommer la feuille"))
        a_del = menu.addAction(tr("Supprimer la feuille"))
        chosen = menu.exec_(e.globalPos())
        if chosen is a_ren:
            self.start_edit(i)
        elif chosen is a_del:
            self.delete_requested.emit(i)

    def start_edit(self, i):
        self.finish_edit(False)
        win = self.window()
        title = win.project.folios[i].title if hasattr(win, "project") and i < len(win.project.folios) else ""
        ed = QLineEdit(title, self)
        r = self.tabRect(i)
        ed.setGeometry(r.adjusted(2, 2, -2, -2))
        ed.selectAll()
        ed.show()
        ed.setFocus()
        ed.editingFinished.connect(lambda: self.finish_edit(True))
        self.editor, self.edit_index = ed, i

    def keyPressEvent(self, e):
        super().keyPressEvent(e)

    def finish_edit(self, commit):
        ed, self.editor = self.editor, None
        if ed is None:
            return
        text = ed.text().strip()
        ed.blockSignals(True)
        ed.hide()
        ed.deleteLater()
        if commit and text:
            self.rename_requested.emit(self.edit_index, text)


class SheetTabs(QTabWidget):
    def __init__(self):
        super().__init__()
        self.bar = SheetTabBar()
        self.setTabBar(self.bar)
        self.setTabPosition(QTabWidget.South)
        self.add_btn = QToolButton(self)   # « + » juste à droite du dernier onglet
        self.add_btn.setText("+")
        self.add_btn.setToolTip(tr("Ajouter une nouvelle feuille (folio) à la fin du projet"))
        self.add_btn.setAutoRaise(True)
        self.add_btn.setCursor(Qt.PointingHandCursor)
        f = self.add_btn.font(); f.setBold(True); f.setPointSize(f.pointSize() + 4)
        self.add_btn.setFont(f)
        self.add_btn.clicked.connect(self.bar.add_requested.emit)
        self.bar.layout_changed.connect(self.place_btn)

    def place_btn(self):
        bar = self.bar
        n = bar.count()
        if not n:
            return
        r = bar.tabRect(n - 1)
        top = bar.mapTo(self, r.topRight())
        h = max(r.height() - 4, 18)
        self.add_btn.setGeometry(top.x() + 6, top.y() + 2, h + 6, h)
        self.add_btn.raise_()
        self.add_btn.show()

    def resizeEvent(self, e):
        super().resizeEvent(e)
        QTimer.singleShot(0, self.place_btn)

    def showEvent(self, e):
        super().showEvent(e)
        QTimer.singleShot(0, self.place_btn)


# ---------------------------------------------------------------- fenêtre principale

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowIcon(QIcon(os.path.join(S.APP_DIR, "icone.ico")))
        self.project = M.Project()
        self.path = None
        self.history, self.hpos = [], -1
        self.saved_snapshot = None
        self.sim = None
        self.mode = "select"
        self.show_electrons = False
        self.conn = None
        self.phase_map = {}
        self.connected = set()
        self.xref = {}
        self.xref_go = {}   # id -> [(folio, id visé)] dans l'ordre des lignes de références croisées
        self.flash_ids, self.flash_until = set(), 0
        self.blink = True
        self.hover_id = None
        self.snap_hint = None
        self.ghost = None
        self.place_rot = (0, False)
        self._commit_pending = False
        self._errors = []
        self.restart_args = None   # liste d'arguments : relancer l'application à la fermeture
        self.sim_err_ids = set()
        self.static_errs = []
        self.sim_version = -1
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.last_tick = time.perf_counter()
        self.build_ui()
        self.load_project(self.project)
        self.resize(1500, 950)

    # ---- construction de l'interface
    def build_ui(self):
        self.tabs = SheetTabs()
        self.tabs.currentChanged.connect(self.tab_changed)
        self.tabs.bar.add_requested.connect(self.add_folio_end)
        self.tabs.bar.rename_requested.connect(self.rename_folio)
        self.tabs.bar.delete_requested.connect(self.delete_folio_at)
        self.setCentralWidget(self.tabs)

        lib = QWidget()
        lv = QVBoxLayout(lib)
        lv.setContentsMargins(4, 4, 4, 4)
        self.search = QLineEdit()
        self.search.setPlaceholderText(tr("Rechercher un symbole…"))
        self.library = LibraryTree(self)
        self.search.textChanged.connect(self.library.fill)
        lv.addWidget(self.search)
        lv.addWidget(self.library)
        self.library.fill()
        d = QDockWidget(tr("Bibliothèque"), self)
        d.setObjectName("lib")
        d.setWidget(lib)
        d.setFeatures(QDockWidget.DockWidgetMovable | QDockWidget.DockWidgetFloatable)
        self.addDockWidget(Qt.LeftDockWidgetArea, d)

        self.props = PropertyPanel(self)
        self.meas = MeasurePanel(self)
        self.right_tabs = QTabWidget()
        self.right_tabs.addTab(self.props, tr("Propriétés"))
        self.right_tabs.addTab(self.meas, tr("Mesures"))
        self.props_dock = QDockWidget(tr("Propriétés"), self)
        self.props_dock.setObjectName("props")
        self.props_dock.setWidget(self.right_tabs)
        self.props_dock.setFeatures(QDockWidget.DockWidgetMovable | QDockWidget.DockWidgetFloatable)
        self.addDockWidget(Qt.RightDockWidgetArea, self.props_dock)

        self.errlist = QListWidget()
        self.errlist.itemClicked.connect(self.err_clicked)
        self.errlist.currentItemChanged.connect(lambda *_: self.update_fix_button())
        self.errlist.itemDoubleClicked.connect(lambda it: self.auto_change())
        self.fix_btn = QPushButton(tr("🔧 Automatic Change"))
        self.fix_btn.setToolTip(tr("Le programme propose une correction pour l'erreur sélectionnée "
                                "et l'applique lui-même sur le plan (annulable avec Ctrl+Z)."))
        self.fix_btn.clicked.connect(lambda: self.auto_change())
        self.fix_btn.setEnabled(False)
        self.fix_hint = QLabel("")
        self.fix_hint.setStyleSheet("color:#555")
        err_w = QWidget()
        lay = QVBoxLayout(err_w)
        lay.setContentsMargins(0, 0, 0, 0)
        top = QHBoxLayout()
        top.setContentsMargins(4, 2, 4, 0)
        top.addWidget(self.fix_btn)
        top.addWidget(self.fix_hint, 1)
        lay.addLayout(top)
        lay.addWidget(self.errlist)
        self.err_dock = QDockWidget(tr("Erreurs et alertes"), self)
        self.err_dock.setObjectName("err")
        self.err_dock.setWidget(err_w)
        self.err_dock.setFeatures(QDockWidget.DockWidgetMovable | QDockWidget.DockWidgetFloatable)
        self.addDockWidget(Qt.BottomDockWidgetArea, self.err_dock)
        self.lib_dock = d
        QTimer.singleShot(0, self.size_docks)

        self.status = self.statusBar()
        self.pos_label = QLabel("")
        self.status.addPermanentWidget(self.pos_label)

        mb = self.menuBar()
        st = self.style()

        def act(menu, text, fn, key=None, icon=None, tip=None):
            a = QAction(text, self)
            if key:
                a.setShortcut(QKeySequence(key))
            if icon is not None:
                a.setIcon(st.standardIcon(icon) if isinstance(icon, int) else icon)
            if tip:
                a.setStatusTip(tip)
            a.triggered.connect(fn)
            menu.addAction(a)
            return a

        m = mb.addMenu(tr("&Fichier"))
        self.a_new = act(m, tr("Nouveau projet"), self.new_project, "Ctrl+N", QStyle.SP_FileIcon)
        self.a_open = act(m, tr("Ouvrir… (.elec ou QElectroTech .qet)"), self.open_project, "Ctrl+O",
                          QStyle.SP_DialogOpenButton)
        act(m, tr("Importer un projet QElectroTech (.qet)…"), self.ask_import_qet)
        self.m_examples = m.addMenu(tr("Exemples"))
        self.fill_examples_menu()
        self.a_save = act(m, tr("Enregistrer"), self.save, "Ctrl+S", QStyle.SP_DialogSaveButton)
        act(m, tr("Enregistrer sous…"), self.save_as, "Ctrl+Shift+S")
        m.addSeparator()
        act(m, tr("Exporter en PDF (tous les folios)…"), self.export_pdf, "Ctrl+E")
        act(m, tr("Exporter le folio en image PNG…"), self.export_png)
        act(m, tr("Imprimer…"), self.print_, "Ctrl+P")
        m.addSeparator()
        act(m, tr("Quitter"), self.close, "Ctrl+Q")

        m = mb.addMenu(tr("&Édition"))
        self.a_undo = act(m, tr("Annuler"), self.undo, "Ctrl+Z")
        self.a_redo = act(m, tr("Rétablir"), self.redo, "Ctrl+Y")
        m.addSeparator()
        act(m, tr("Couper"), self.cut, "Ctrl+X")
        act(m, tr("Copier"), self.copy, "Ctrl+C")
        act(m, tr("Coller"), self.paste, "Ctrl+V")
        act(m, tr("Dupliquer"), lambda: (self.copy(), self.paste()), "Ctrl+D")
        act(m, tr("Supprimer"), self.delete_selection, "Delete")
        act(m, tr("Tout sélectionner"), self.select_all, "Ctrl+A")
        m.addSeparator()
        act(m, tr("Pivoter (R)"), self.rotate_selection)
        act(m, tr("Miroir (M)"), self.mirror_selection)

        m = mb.addMenu(tr("F&olio"))
        act(m, tr("Ajouter un folio"), self.add_folio, "Ctrl+T")
        act(m, tr("Supprimer ce folio"), self.delete_folio)
        act(m, tr("Déplacer vers la gauche"), lambda: self.move_folio(-1))
        act(m, tr("Déplacer vers la droite"), lambda: self.move_folio(1))
        act(m, tr("Folio précédent"), lambda: self.tabs.setCurrentIndex(max(0, self.tabs.currentIndex() - 1)), "Ctrl+PgUp")
        act(m, tr("Folio suivant"), lambda: self.tabs.setCurrentIndex(self.tabs.currentIndex() + 1), "Ctrl+PgDown")

        m = mb.addMenu(tr("&Outils"))
        act(m, tr("Vérifier le schéma"), self.run_checks, "F7")
        act(m, tr("Numéroter les fils automatiquement"), self.number_wires)
        act(m, tr("Nomenclature et plan de bornes…"), self.show_reports, "F8")
        act(m, tr("Éditeur de symboles…"), self.open_symbol_editor)

        m = mb.addMenu(tr("&Simulation"))
        self.a_sim = act(m, tr("Démarrer la simulation"), self.toggle_sim, "F5")
        self.a_elec = act(m, tr("Montrer le sens réel des électrons (du − vers le +)"), self.toggle_electrons)
        self.a_elec.setCheckable(True)
        self.a_elec.setStatusTip(tr("Décoché : sens conventionnel du courant (du + vers le −, de la phase vers le neutre)."))

        m = mb.addMenu(tr("&Aide"))
        act(m, tr("Raccourcis et mode d'emploi"), self.show_help, "F1")

        m = mb.addMenu(tr("&Langue"))
        self.lang_actions = []
        for code, label in i18n.LANGUAGES:
            a = act(m, label, lambda _=False, c=code: self.change_language(c))
            a.setCheckable(True)
            a.setChecked(code == i18n.language())
            self.lang_actions.append(a)

        tb = QToolBar(tr("Outils"))
        tb.setObjectName("tools")
        tb.setIconSize(QSize(18, 18))
        tb.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        self.addToolBar(tb)
        for a in (self.a_new, self.a_open, self.a_save):
            tb.addAction(a)
        tb.addSeparator()
        self.mode_actions = {}
        for mode, text, tip in (("select", tr("Sélection (S)"), tr("Sélectionner et déplacer")),
                                ("wire", tr("Fil (W)"), tr("Tracer un fil : clique de borne en borne")),
                                ("text", tr("Texte (T)"), tr("Ajouter un texte libre"))):
            a = QAction(text, self)
            a.setCheckable(True)
            a.setStatusTip(tip)
            a.triggered.connect(lambda _, m=mode: self.set_mode(m))
            tb.addAction(a)
            self.mode_actions[mode] = a
        tb.addSeparator()
        tb.addAction(self.a_undo)
        tb.addAction(self.a_redo)
        tb.addSeparator()
        a = QAction(tr("Vérifier"), self); a.triggered.connect(self.run_checks); tb.addAction(a)
        spacer = QWidget(); spacer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        tb.addWidget(spacer)
        self.sim_btn = QToolButton()
        self.sim_btn.setDefaultAction(self.a_sim)
        self.sim_btn.setToolButtonStyle(Qt.ToolButtonTextOnly)
        self.sim_btn.setStyleSheet("QToolButton{background:#1E9E3C;color:white;font-weight:bold;padding:5px 14px;"
                                   "border-radius:4px} QToolButton:hover{background:#178232}")
        tb.addWidget(self.sim_btn)
        self.edit_actions = [a for a in self.findChildren(QAction) if a is not self.a_sim and a not in self.lang_actions
                             and a.text() not in (
            tr("Quitter"), tr("Folio précédent"), tr("Folio suivant"), tr("Raccourcis et mode d'emploi"),
            tr("Exporter en PDF (tous les folios)…"), tr("Exporter le folio en image PNG…"), tr("Imprimer…"))]
        self.update_mode_buttons()

    def size_docks(self):
        self.resizeDocks([self.err_dock], [max(90, self.height() // 8)], Qt.Vertical)
        self.resizeDocks([self.lib_dock, self.props_dock], [max(220, self.width() // 6)] * 2, Qt.Horizontal)

    # ---- projet et historique
    def load_project(self, project, path=None):
        self.stop_sim()
        self.qet_source = None
        self.project = project
        self.path = path
        snap = project.dumps()
        self.history, self.hpos = [snap], 0
        self.saved_snapshot = snap
        self.rebuild_tabs()
        self.refresh_all()
        self.update_title()
        self.set_errors([], "")

    def rebuild_tabs(self, keep=0):
        self.detach_ghost()   # sinon le fantôme est détruit avec l'ancienne scène
        for i in range(self.tabs.count()):
            self.view(i).ghost = None
        self.tabs.blockSignals(True)
        while self.tabs.count():
            w = self.tabs.widget(0)
            self.tabs.removeTab(0)
            w.deleteLater()
        for fi, f in enumerate(self.project.folios):
            sc = FolioScene(self, fi)
            sc.selectionChanged.connect(self.selection_changed)
            v = FolioView(self, sc)
            self.tabs.addTab(v, "")
        self.tabs.setCurrentIndex(min(keep, self.tabs.count() - 1))
        self.tabs.blockSignals(False)
        self.update_tab_titles()
        if self.mode == "place" and self.ghost is None:
            self.set_mode("select")

    def update_tab_titles(self):
        for i, f in enumerate(self.project.folios):
            self.tabs.setTabText(i, f"{i + 1} · {f.title}")

    def view(self, i=None):
        return self.tabs.widget(self.tabs.currentIndex() if i is None else i)

    def scene(self, i=None):
        v = self.view(i)
        return v.scene() if v else None

    def current_folio(self):
        return self.project.folios[max(0, self.tabs.currentIndex())]

    def compute_xref(self):
        p = self.project
        x, go = {}, {}
        masters = M.masters(p)
        lgroups = M.link_groups(p)
        for tag, (fi, e) in masters.items():
            lines, tg = [], []
            for sfi, sl in M.slaves_of(p, tag):
                s = sl.symbol()
                kind = {"NO": tr("NO"), "NC": tr("NF"), "CO": tr("NO/NF")}.get(s.get("contact"), "")
                lines.append(f"{kind} {sl.param('num', '')}  /{M.location(p, sfi, sl.x, sl.y)}")
                tg.append((sfi, sl.id))
            x[e.id] = lines[:10] + (["…"] if len(lines) > 10 else [])
            go[e.id] = tg[:10]
        for fi, e in p.all_elements():
            s = e.symbol()
            if not s:
                continue
            if s.get("role") == "slave":
                m = masters.get(e.tag)
                x[e.id] = [f"/{M.location(p, m[0], m[1].x, m[1].y)}" if m else tr("(aucune bobine)")]
                go[e.id] = [(m[0], m[1].id) if m else None]
            elif s["kind"] == "link":
                # comme QElectroTech : chaque renvoi affiche la position du renvoi auquel il est lié
                d = M.link_dir(e)
                others = M.link_partners(p, e, lgroups)
                arrow = "→" if d == "next" else "←"
                x[e.id] = [f"{arrow} /{M.location(p, ofi, o.x, o.y)}" for ofi, o in others] or \
                    [tr("(sans folio précédent)") if d == "next" else tr("(sans folio suivant)")]
                go[e.id] = [(ofi, o.id) for ofi, o in others]
        self.xref = x
        self.xref_go = go

    def goto_element(self, fi, oid):
        """Affiche le folio fi, centre la vue sur l'objet et le fait clignoter."""
        if not (0 <= fi < self.tabs.count()):
            return
        self.tabs.setCurrentIndex(fi)
        sc, v = self.scene(), self.view()
        it = sc.item_for(oid)
        if it is None:
            return
        if self.mode != "sim":
            sc.clearSelection()
            it.setSelected(True)
        v.centerOn(it.sceneBoundingRect().center())
        self.flash([oid])
        _, o = self.project.find_element(oid)
        name = f"-{o.tag}" if o is not None and o.tag else (tr(o.symbol()["name"]) if o is not None and o.symbol() else "")
        self.status.showMessage(tr("Folio {0} « {1} » : {2}").format(fi + 1, self.project.folios[fi].title, name), 5000)

    def wire_phase(self, w):
        k = self.conn.wire_keys.get(w.id) if self.conn else None
        return self.phase_map.get(self.conn.net.get(k[0])) if k else None

    def refresh_all(self):
        self.conn = M.Connectivity(self.project)
        self.phase_map = M.phase_nets(self.project, self.conn)
        self.connected = self.conn.connected_pins()
        self.compute_xref()
        self._syncing = True
        for i in range(self.tabs.count()):
            self.scene(i).sync()
        self._syncing = False
        self.update_tab_titles()
        self.props.refresh()
        self.a_undo.setEnabled(self.hpos > 0)
        self.a_redo.setEnabled(self.hpos < len(self.history) - 1)

    def commit_later(self):
        if not self._commit_pending:
            self._commit_pending = True
            QTimer.singleShot(0, self.commit)

    def commit(self):
        self._commit_pending = False
        for f in self.project.folios:
            M.clean_wires(f)
        snap = self.project.dumps()
        if snap != self.history[self.hpos]:
            del self.history[self.hpos + 1:]
            self.history.append(snap)
            if len(self.history) > 200:
                self.history.pop(0)
            self.hpos = len(self.history) - 1
            self.update_title()
        self.refresh_all()

    def restore(self, i):
        self.hpos = i
        keep = self.tabs.currentIndex()
        self.project = M.Project.loads(self.history[i])
        if self.tabs.count() != len(self.project.folios):
            self.rebuild_tabs(keep)
        else:
            for k in range(self.tabs.count()):
                self.scene(k).clearSelection()
        self.refresh_all()
        self.update_title()

    def undo(self):
        if self.mode != "sim" and self.hpos > 0:
            self.restore(self.hpos - 1)

    def redo(self):
        if self.mode != "sim" and self.hpos < len(self.history) - 1:
            self.restore(self.hpos + 1)

    def modified(self):
        return self.history[self.hpos] != self.saved_snapshot

    def update_title(self):
        name = os.path.basename(self.path) if self.path else tr("sans titre")
        self.setWindowTitle(f"{name}{' *' if self.modified() else ''} — {APP_NAME}")

    # ---- fichiers
    def confirm_discard(self):
        self.props.flush()
        if self.modified():
            self.commit()
        if not self.modified():
            return True
        r = QMessageBox.question(self, APP_NAME, tr("Enregistrer les modifications du projet ?"),
                                 QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel)
        if r == QMessageBox.Save:
            return self.save()
        return r == QMessageBox.Discard

    def new_project(self):
        if self.confirm_discard():
            self.load_project(M.Project())

    def open_project(self, path=None):
        if not self.confirm_discard():
            return
        if not path:
            path, _ = QFileDialog.getOpenFileName(
                self, tr("Ouvrir un projet"), self.default_dir(),
                tr("Tous les schémas (*.elec *.qet);;Projets électriques (*.elec);;"
                "Projets QElectroTech (*.qet);;Tous les fichiers (*.*)"))
        if not path:
            return
        if path.lower().endswith(".qet"):
            self.import_qet(path)
            return
        try:
            with open(path, encoding="utf-8") as f:
                p = M.Project.loads(f.read())
        except Exception as ex:
            QMessageBox.critical(self, APP_NAME, tr("Impossible d'ouvrir ce fichier :\n{0}").format(ex))
            return
        self.load_project(p, path)
        self.status.showMessage(tr("Projet ouvert : {0}").format(path), 5000)

    def ask_import_qet(self):
        if not self.confirm_discard():
            return
        path, _ = QFileDialog.getOpenFileName(self, tr("Importer un projet QElectroTech"), self.default_dir(),
                                              tr("Projets QElectroTech (*.qet)"))
        if path:
            self.import_qet(path)

    def import_qet(self, path):
        import qet_import
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            p, rep = qet_import.load(path)
        except Exception as ex:
            QApplication.restoreOverrideCursor()
            QMessageBox.critical(self, APP_NAME, tr("Impossible d'importer ce fichier QElectroTech :\n{0}").format(ex))
            return
        QApplication.restoreOverrideCursor()
        # pas de chemin : le fichier .qet d'origine n'est jamais modifié ; « Enregistrer » crée un .elec
        self.load_project(p, None)
        self.qet_source = path
        QMessageBox.information(
            self, tr("Import QElectroTech"),
            tr("Fichier importé : {0}\n\n{1}\n\n"
            "Le fichier d'origine n'est pas modifié. Utilise « Enregistrer » pour garder une copie .elec.").format(os.path.basename(path), rep.text()))
        self.status.showMessage(tr("Importé depuis QElectroTech : {0}").format(path), 8000)

    EXAMPLE_NAMES = {
        "moteur et eclairage": tr("Moteur, éclairage et prises (démarrage direct)"),
        "alimentation 24 V continu et relais": tr("Alimentation 24 V continu (convertisseur AC/DC) et relais"),
        "inverseur de sens de marche": tr("Inverseur de sens de marche (2 contacteurs verrouillés)"),
        "telerupteur et minuterie": tr("Télérupteur et minuterie d'escalier"),
        "transformateur 24 V et pompe a flotteur": tr("Transformateur 230/24 V AC : pompe à flotteur"),
        "tableau electrique logement": tr("Tableau électrique d'un logement (NF C 15-100)"),
    }

    def example_files(self):
        d = os.path.join(S.APP_DIR, "exemples")
        files = sorted(f for f in os.listdir(d) if f.lower().endswith(".elec")) if os.path.isdir(d) else []
        first = "Exemple - moteur et eclairage.elec"
        if first in files:
            files.remove(first)
            files.insert(0, first)
        return [os.path.join(d, f) for f in files]

    def fill_examples_menu(self):
        self.m_examples.clear()
        for path in self.example_files():
            key = os.path.splitext(os.path.basename(path))[0].replace("Exemple - ", "")
            a = QAction(self.EXAMPLE_NAMES.get(key, key), self)
            a.setStatusTip(os.path.basename(path))
            a.triggered.connect(lambda _=False, pth=path: self.open_example(pth))
            self.m_examples.addAction(a)
        if not self.m_examples.actions():
            a = QAction(tr("(aucun exemple trouvé)"), self)
            a.setEnabled(False)
            self.m_examples.addAction(a)

    def open_example(self, path=None):
        path = path or os.path.join(S.APP_DIR, "exemples", "Exemple - moteur et eclairage.elec")
        if not os.path.exists(path):
            QMessageBox.information(self, APP_NAME, tr("Le fichier d'exemple est introuvable."))
            return
        if not self.confirm_discard():
            return
        with open(path, encoding="utf-8") as f:
            p = M.Project.loads(f.read())
        self.load_project(p, None)  # pas de chemin : l'exemple d'origine n'est jamais écrasé
        self.status.showMessage(tr("Exemple ouvert (une copie : l'original n'est jamais modifié). "
                                "Lis la note sur le folio, puis appuie sur F5 pour lancer la simulation."), 10000)

    def default_dir(self):
        if self.path:
            return os.path.dirname(self.path)
        d = os.path.join(os.path.expanduser("~"), "Documents")
        return d if os.path.isdir(d) else os.path.expanduser("~")

    def save(self):
        if not self.path:
            return self.save_as()
        try:
            tmp = self.path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                f.write(self.project.dumps())
            os.replace(tmp, self.path)
        except Exception as ex:
            QMessageBox.critical(self, APP_NAME, tr("Enregistrement impossible :\n{0}").format(ex))
            return False
        self.saved_snapshot = self.history[self.hpos]
        self.update_title()
        self.status.showMessage(tr("Enregistré : {0}").format(self.path), 4000)
        return True

    def save_as(self):
        src = getattr(self, "qet_source", None)
        if src and not self.path:
            start = os.path.splitext(src)[0] + ".elec"
        else:
            start = os.path.join(self.default_dir(), (self.project.title or "projet") + ".elec")
        path, _ = QFileDialog.getSaveFileName(self, tr("Enregistrer le projet"), start, tr("Projets électriques (*.elec)"))
        if not path:
            return False
        if not path.lower().endswith(".elec"):
            path += ".elec"
        self.path = path
        return self.save()

    def change_language(self, code):
        for a, (c, _) in zip(self.lang_actions, i18n.LANGUAGES):
            a.setChecked(c == i18n.language())
        if code == i18n.language():
            return
        # question posée dans la nouvelle langue (l'interface reste dans l'ancienne jusqu'au redémarrage)
        current = i18n.language()
        i18n.set_language(code)
        msg = tr("La langue sera appliquée après le redémarrage du programme. Redémarrer maintenant ?")
        i18n.set_language(current)
        i18n.save_language(code)
        if QMessageBox.question(self, APP_NAME, msg, QMessageBox.Yes | QMessageBox.No) != QMessageBox.Yes:
            return
        self.restart_args = []
        if self.close():
            if self.path and os.path.exists(self.path) and not self.modified():
                self.restart_args = [self.path]
        else:
            self.restart_args = None

    def closeEvent(self, e):
        if self.confirm_discard():
            self.stop_sim()
            e.accept()
        else:
            e.ignore()

    # ---- export et impression
    def render_folios(self, painter, target_rect_fn, new_page_fn):
        self.clear_all_selection()
        for i in range(self.tabs.count()):
            if i:
                new_page_fn()
            sc = self.scene(i)
            sc.export_mode = True
            sc.render(painter, target_rect_fn(), QRectF(0, 0, M.FOLIO_W, M.FOLIO_H), Qt.KeepAspectRatio)
            sc.export_mode = False

    def make_printer(self):
        pr = QPrinter(QPrinter.HighResolution)
        pr.setPageSize(QPageSize(QPageSize.A3))
        pr.setPageOrientation(QPageLayout.Landscape)
        pr.setFullPage(True)
        return pr

    def export_pdf(self):
        path, _ = QFileDialog.getSaveFileName(self, tr("Exporter en PDF"),
                                              os.path.join(self.default_dir(), (self.project.title or "projet") + ".pdf"),
                                              tr("PDF (*.pdf)"))
        if not path:
            return
        pr = self.make_printer()
        pr.setOutputFormat(QPrinter.PdfFormat)
        pr.setOutputFileName(path)
        p = QPainter(pr)
        self.render_folios(p, lambda: QRectF(pr.pageRect(QPrinter.DevicePixel)), pr.newPage)
        p.end()
        self.status.showMessage(tr("PDF créé : {0}").format(path), 6000)

    def export_png(self):
        path, _ = QFileDialog.getSaveFileName(self, tr("Exporter le folio en PNG"),
                                              os.path.join(self.default_dir(), self.current_folio().title + ".png"),
                                              tr("Image PNG (*.png)"))
        if not path:
            return
        img = QImage(M.FOLIO_W * 2, M.FOLIO_H * 2, QImage.Format_RGB32)
        img.fill(Qt.white)
        p = QPainter(img)
        p.setRenderHint(QPainter.Antialiasing)
        sc = self.scene()
        sc.clearSelection()
        sc.export_mode = True
        sc.render(p, QRectF(0, 0, img.width(), img.height()), QRectF(0, 0, M.FOLIO_W, M.FOLIO_H))
        sc.export_mode = False
        p.end()
        img.save(path)
        self.status.showMessage(tr("Image créée : {0}").format(path), 6000)

    def print_(self):
        pr = self.make_printer()
        if QPrintDialog(pr, self).exec_() != QDialog.Accepted:
            return
        p = QPainter(pr)
        self.render_folios(p, lambda: QRectF(pr.pageRect(QPrinter.DevicePixel)), pr.newPage)
        p.end()

    # ---- modes et outils
    def detach_ghost(self):
        """Retire le fantôme de placement de sa scène (sans l'effacer) ; tolère un fantôme déjà détruit."""
        g = self.ghost
        if g is None:
            return
        try:
            sc = g.scene()
            if sc:
                sc.removeItem(g)
        except RuntimeError:   # objet Qt déjà supprimé avec sa scène
            self.ghost = None

    def set_mode(self, mode):
        if self.mode == "sim" and mode != "sim":
            return
        self.detach_ghost()
        if mode != "place":
            self.ghost = None
        for i in range(self.tabs.count()):
            v = self.view(i)
            v.wire_cancel()
            v.ghost = None
            v.setDragMode(QGraphicsView.RubberBandDrag if mode == "select" else QGraphicsView.NoDrag)
            v.viewport().setCursor(Qt.CrossCursor if mode in ("wire", "place", "text") else Qt.ArrowCursor)
        self.mode = mode
        self.snap_hint = None
        self.update_mode_buttons()
        msgs = {"select": tr("Sélection : clique ou encadre pour sélectionner, glisse pour déplacer. "
                          "R pivote, M miroir, Suppr efface."),
                "wire": tr("Fil : clique sur une borne, puis à chaque coude, puis sur la borne d'arrivée. "
                        "Double-clic ou clic droit pour terminer, Échap pour annuler."),
                "place": tr("Placement : clique sur le folio pour poser le symbole (R pour pivoter). Échap pour arrêter."),
                "text": tr("Texte : clique à l'endroit du texte.")}
        if mode in msgs:
            self.status.showMessage(msgs[mode])

    def update_mode_buttons(self):
        for m, a in self.mode_actions.items():
            a.setChecked(self.mode == m)

    def start_place(self, sid):
        if self.mode == "sim":
            return
        self.set_mode("place")
        self.ghost = GhostItem(sid)
        self.ghost.set_rot(*self.place_rot)
        self.view().setFocus()

    def new_element(self, sid, x, y, rot=0, mirror=False):
        p = self.project
        s = S.get(sid)
        e = M.Element(p.new_id(), sid, x, y, rot, mirror)
        if s.get("role") == "slave":
            ms = M.masters(p)
            pref = [t for t in ms if M.split_tag(t)[0] == s["prefix"]]
            e.tag = (pref or list(ms) or [""])[-1]
        elif s["kind"] == "borne":
            tags = [o for _, o in p.all_elements() if o.symbol() and o.symbol()["kind"] == "borne"]
            e.tag = tags[-1].tag if tags else "X1"
            nums = [int(o.param("num")) for o in tags if o.tag == e.tag and str(o.param("num")).isdigit()]
            e.params["num"] = str(max(nums, default=0) + 1)
        elif s["kind"] == "link":
            # un folio précédent reprend le dernier folio suivant resté seul (et inversement), sinon nom nouveau
            free = M.free_link_names(p, M.link_dir(e))
            e.params["nom"] = free[-1] if free else M.new_link_name(p)
        elif s["prefix"]:
            e.tag = M.next_tag(p, s["prefix"])
        return e

    def place_symbol(self, scene, sp):
        sid = self.ghost.el.sym if self.ghost else None
        if not sid:
            return
        e = self.new_element(sid, M.snap(sp.x()), M.snap(sp.y()), *self.place_rot)
        e.x, e.y = self.free_spot(scene.folio, e, e.x, e.y)
        scene.folio.elements.append(e)
        scene.clearSelection()
        self.commit()
        it = scene.item_for(e.id)
        if it:
            it.setSelected(True)
        self.status.showMessage(tr("{0} placé{1}. "
                                "Clique à nouveau pour en poser un autre, Échap pour arrêter.").format(tr(e.symbol()['name']), ' : -' + e.tag if e.tag else ''))

    def free_spot(self, folio, el, x, y):
        """Position libre la plus proche de (x, y) pour l'élément (aucun chevauchement d'appareils)."""
        el.x, el.y = x, y
        d = M.free_offset(folio, [el], max_dist=400) or (0, 0)
        el.x, el.y = x + d[0], y + d[1]
        return el.x, el.y

    def add_wire(self, scene, pts):
        f = scene.folio
        w = M.Wire(self.project.new_id(), pts)
        f.wires.append(w)
        for q in (pts[0], pts[-1]):
            M.split_wires_at(self.project, f, q, exclude=w)
        self.commit()

    def add_note(self, scene, sp):
        text, ok = QInputDialog.getMultiLineText(self, tr("Texte"), tr("Texte à afficher :"))
        if ok and text.strip():
            scene.folio.notes.append(M.Note(self.project.new_id(), M.snap(sp.x()), M.snap(sp.y()), text.strip()))
            self.commit()

    def selected_objects(self):
        sc = self.scene()
        if not sc:
            return []
        out = []
        for it in sc.selectedItems():
            if isinstance(it, ElementItem):
                out.append(("element", it.el))
            elif isinstance(it, WireItem):
                out.append(("wire", it.wire))
            elif isinstance(it, NoteItem):
                out.append(("note", it.note))
        return out

    def selection_changed(self):
        if not getattr(self, "_syncing", False):
            self.props.refresh()

    def tab_changed(self, i):
        if self.mode in ("wire", "place", "text"):
            self.set_mode("select")
        self.props.refresh()
        v = self.view()
        if v and not v.fitted:
            v.fitted = True
            QTimer.singleShot(0, v.fit)

    def clear_all_selection(self):
        for i in range(self.tabs.count()):
            self.scene(i).clearSelection()

    def rotate_selection(self):
        if self.mode == "place" and self.ghost:
            r, m = self.place_rot
            self.place_rot = ((r + 90) % 360, m)
            self.ghost.set_rot(*self.place_rot)
            return
        self.transform_selection(lambda e: setattr(e, "rot", (e.rot + 90) % 360))

    def mirror_selection(self):
        if self.mode == "place" and self.ghost:
            r, m = self.place_rot
            self.place_rot = (r, not m)
            self.ghost.set_rot(*self.place_rot)
            return
        self.transform_selection(lambda e: setattr(e, "mirror", not e.mirror))

    def transform_selection(self, fn):
        if self.mode == "sim":
            return
        els = [o for k, o in self.selected_objects() if k == "element"]
        if not els:
            return
        f = self.current_folio()
        ids = {e.id for e in els}
        n_before = len(M.overlaps(f, ids))
        saved = [(e, e.rot, e.mirror, {n: (x, y) for n, x, y, _ in M.pins(e)}) for e in els]
        for e in els:
            fn(e)
        if len(M.overlaps(f, ids)) > n_before:
            for e, rot, mirror, _ in saved:
                e.rot, e.mirror = rot, mirror
            self.status.showMessage(tr("Impossible : après rotation / retournement, l'appareil chevaucherait un autre "
                                    "appareil. Écarte-le d'abord."), 5000)
            return
        for e, _, _, before in saved:
            after = {n: (x, y) for n, x, y, _ in M.pins(e)}
            for n, old in before.items():
                new = after[n]
                for w in f.wires:
                    if tuple(w.pts[0]) == old:
                        w.pts = adjust_end(w.pts, "a", *new)
                    elif tuple(w.pts[-1]) == old:
                        w.pts = adjust_end(w.pts, "b", *new)
        self.commit()

    def nudge(self, dx, dy):
        sel = self.selected_objects()
        if not sel:
            return
        v = self.view()
        step = v.move_drag(QPointF(0, 0))
        step(QPointF(dx, dy))
        step(None)
        self.commit()

    def select_all(self):
        if self.mode == "select":
            for it in self.scene().items():
                if isinstance(it, (ElementItem, WireItem, NoteItem)):
                    it.setSelected(True)

    def delete_selection(self):
        if self.mode != "select":
            return
        f = self.current_folio()
        sel = self.selected_objects()
        if not sel:
            return
        ids = {o.id for k, o in sel}
        f.elements = [e for e in f.elements if e.id not in ids]
        f.wires = [w for w in f.wires if w.id not in ids]
        f.notes = [n for n in f.notes if n.id not in ids]
        self.commit()

    # ---- presse-papiers
    def copy(self):
        if self.mode != "select":
            return
        sel = self.selected_objects()
        if not sel:
            return
        f = self.current_folio()
        els = [o for k, o in sel if k == "element"]
        pinset = {(x, y) for e in els for _, x, y, _ in M.pins(e)}
        wires = {o.id: o for k, o in sel if k == "wire"}
        for w in f.wires:
            if tuple(w.pts[0]) in pinset and tuple(w.pts[-1]) in pinset:
                wires[w.id] = w
        data = {"elements": [e.to_dict() for e in els], "wires": [w.to_dict() for w in wires.values()],
                "notes": [o.to_dict() for k, o in sel if k == "note"]}
        md = QMimeData()
        md.setData(CLIP_MIME, json.dumps(data).encode())
        md.setText(tr("{0} élément(s) de schéma").format(len(els)))
        QApplication.clipboard().setMimeData(md)
        self.status.showMessage(tr("Copié : {0} élément(s), {1} fil(s).").format(len(els), len(wires)), 3000)

    def cut(self):
        self.copy()
        self.delete_selection()

    def paste(self):
        if self.mode != "select":
            return
        md = QApplication.clipboard().mimeData()
        if not md.hasFormat(CLIP_MIME):
            return
        data = json.loads(bytes(md.data(CLIP_MIME)).decode())
        p, f, sc = self.project, self.current_folio(), self.scene()
        sc.clearSelection()
        new_ids = []
        used = {e.tag for _, e in p.all_elements()}
        for d in data["elements"]:
            e = M.Element.from_dict(d)
            e.id = p.new_id()
            e.x += 40; e.y += 40
            s = e.symbol()
            if s and e.tag and s.get("role") != "slave" and s["kind"] != "borne" and e.tag in used:
                e.tag = M.next_tag(p, M.split_tag(e.tag)[0] or s["prefix"])
            used.add(e.tag)
            f.elements.append(e)
            new_ids.append(e.id)
        for d in data["wires"]:
            w = M.Wire.from_dict(d)
            w.id = p.new_id()
            w.pts = [[q[0] + 40, q[1] + 40] for q in w.pts]
            f.wires.append(w)
            new_ids.append(w.id)
        for d in data["notes"]:
            n = M.Note.from_dict(d)
            n.id = p.new_id()
            n.x += 40; n.y += 40
            f.notes.append(n)
            new_ids.append(n.id)
        new_els = [e for e in f.elements if e.id in new_ids]
        d = M.free_offset(f, new_els, max_dist=800) or (0, 0)
        if d != (0, 0):
            for e in new_els:
                e.x += d[0]; e.y += d[1]
            for w in f.wires:
                if w.id in new_ids:
                    w.pts = [[q[0] + d[0], q[1] + d[1]] for q in w.pts]
            for n in f.notes:
                if n.id in new_ids:
                    n.x += d[0]; n.y += d[1]
        self.commit()
        for it in sc.items():
            if FolioScene.obj_id(it) in new_ids:
                it.setSelected(True)

    # ---- folios
    def add_folio(self):
        if self.mode == "sim":
            return
        i = self.tabs.currentIndex() + 1
        self.project.add_folio(tr("Folio {0}").format(len(self.project.folios) + 1), i)
        self.commit()
        self.rebuild_tabs(i)
        self.refresh_all()

    def add_folio_end(self):
        """Bouton « + » : nouvelle feuille à la fin du projet."""
        if self.mode == "sim":
            self.status.showMessage(tr("Arrête la simulation (F5) pour ajouter une feuille."), 4000)
            return
        i = len(self.project.folios)
        self.project.add_folio(tr("Folio {0}").format(i + 1), i)
        self.commit()
        self.rebuild_tabs(i)
        self.refresh_all()

    def rename_folio(self, i, title):
        if self.mode == "sim":
            self.status.showMessage(tr("Arrête la simulation (F5) pour renommer une feuille."), 4000)
            return
        if 0 <= i < len(self.project.folios) and self.project.folios[i].title != title:
            self.project.folios[i].title = title
            self.commit()

    def delete_folio(self):
        self.delete_folio_at(self.tabs.currentIndex())

    def delete_folio_at(self, i):
        if self.mode == "sim":
            return
        if len(self.project.folios) == 1:
            QMessageBox.information(self, APP_NAME, tr("Un projet doit garder au moins un folio."))
            return
        if not 0 <= i < len(self.project.folios):
            return
        if QMessageBox.question(self, APP_NAME, tr("Supprimer le folio « {0} » "
                                                "et tout son contenu ?").format(self.project.folios[i].title)) != QMessageBox.Yes:
            return
        del self.project.folios[i]
        self.rebuild_tabs(max(0, i - 1))   # d'abord : les scènes doivent correspondre aux folios restants
        self.commit()

    def move_folio(self, d):
        if self.mode == "sim":
            return
        i = self.tabs.currentIndex()
        j = i + d
        if 0 <= j < len(self.project.folios):
            fs = self.project.folios
            fs[i], fs[j] = fs[j], fs[i]
            self.commit()
            self.rebuild_tabs(j)
            self.refresh_all()

    # ---- outils
    def number_wires(self):
        if self.mode == "sim":
            return
        n = M.auto_number(self.project)
        self.commit()
        self.status.showMessage(tr("Fils numérotés : {0} potentiels numérotés (L1, L2, L3, N, PE pour le réseau).").format(n), 5000)

    def run_checks(self):
        errs = checks.run(self.project)
        self.set_errors(errs, tr("Vérification"))
        ne = sum(1 for e in errs if e.sev == "error")
        nw = len(errs) - ne
        self.status.showMessage(tr("Vérification : {0} erreur(s), {1} alerte(s).").format(ne, nw) if errs
                                else tr("Vérification : aucun problème trouvé."), 6000)
        self.err_dock.raise_()
        return errs

    def set_errors(self, errs, source):
        self._errors = list(errs)
        self.errlist.clear()
        if not errs and source:
            it = QListWidgetItem(tr("✔  {0} : aucun problème.").format(source))
            it.setForeground(QColor("#1E7E34"))
            self.errlist.addItem(it)
        for e in errs:
            icon = {"error": "⛔", "warning": "⚠", "info": "ℹ"}.get(e.sev, "•")
            when = f"[{e.time:5.1f} s] " if getattr(e, "time", None) is not None else ""
            fx = getattr(e, "fix", None)
            it = QListWidgetItem(f"{icon}  {when}{e.msg}" + ("   🔧" if fx else ""))
            it.setForeground(QColor("#B00020") if e.sev == "error" else QColor("#9A5B00"))
            it.setData(Qt.UserRole, len(self.errlist))
            it.setToolTip(e.msg + (tr("\n🔧 Correction possible : {0}").format(fx[0]) if fx else ""))
            self.errlist.addItem(it)
        nfix = sum(1 for e in errs if getattr(e, "fix", None))
        self.err_dock.setWindowTitle(tr("Erreurs et alertes ({0})").format(len(errs)))
        self.fix_hint.setText(tr("{0} problème(s) corrigeable(s) automatiquement (marqués 🔧) : "
                              "sélectionne-en un puis clique sur le bouton.").format(nfix) if nfix else "")
        self.update_fix_button()

    def selected_error(self):
        it = self.errlist.currentItem()
        if it is None:
            return None
        i = it.data(Qt.UserRole)
        if i is None or i >= len(self._errors):
            return None
        return self._errors[i]

    def update_fix_button(self):
        e = self.selected_error()
        self.fix_btn.setEnabled(e is not None and getattr(e, "fix", None) is not None and self.mode != "sim")

    def auto_change(self, confirm=True):
        e = self.selected_error()
        if e is None or not getattr(e, "fix", None):
            return False
        if self.mode == "sim":
            QMessageBox.information(self, tr("Automatic Change"), tr("Arrête la simulation (F5) avant de modifier le plan."))
            return False
        text, fn = e.fix
        if confirm:
            r = QMessageBox.question(self, tr("Automatic Change"),
                                     tr("Problème :\n{0}\n\nLe programme propose :\n{1}\n\n"
                                     "Appliquer cette modification au plan ? (Ctrl+Z pour annuler ensuite)").format(e.msg, text),
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes)
            if r != QMessageBox.Yes:
                return False
        ids = list(e.els) + list(e.wires)
        fn(self.project)
        self.commit()
        errs = self.run_checks()
        self.status.showMessage(tr("Automatic Change appliqué : {0}  Il reste {1} problème(s).").format(text, len(errs)), 8000)
        alive = [i for i in ids if self.project.find_element(i)[1] is not None
                 or self.project.find_wire(i)[1] is not None]
        if alive:
            self.flash(alive)
        return True

    def err_clicked(self, it):
        i = it.data(Qt.UserRole)
        if i is None or i >= len(self._errors):
            return
        e = self._errors[i]
        ids = list(e.els) + list(e.wires)
        if not ids:
            return
        fi = None
        for oid in ids:
            f1, o = self.project.find_element(oid)
            if o is None:
                f1, o = self.project.find_wire(oid)
            if o is not None:
                fi = f1
                break
        if fi is None:
            return
        self.tabs.setCurrentIndex(fi)
        sc, v = self.scene(), self.view()
        rect = QRectF()
        if self.mode != "sim":
            sc.clearSelection()
        for oid in ids:
            itm = sc.item_for(oid)
            if itm:
                if self.mode != "sim":
                    itm.setSelected(True)
                rect = rect.united(itm.sceneBoundingRect())
        if not rect.isNull():
            v.centerOn(rect.center())
        self.flash(ids)

    def flash(self, ids, secs=2.5):
        self.flash_ids = set(ids)
        self.flash_until = time.perf_counter() + secs
        if not self.timer.isActive():
            self.timer.start(33)

    def is_flashing(self, oid):
        if oid in self.flash_ids and time.perf_counter() < self.flash_until:
            return self.blink
        return self.sim is not None and oid in self.sim_err_ids and self.blink

    def show_reports(self):
        ReportsDialog(self).exec_()

    def open_symbol_editor(self):
        from symbol_editor import SymbolEditor
        SymbolEditor(self).exec_()
        S.load_custom()
        self.library.fill(self.search.text())
        self.refresh_all()

    def show_help(self):
        QMessageBox.information(self, tr("Mode d'emploi"), HELP_TEXT)

    def show_pos(self, sp):
        fi = self.tabs.currentIndex()
        self.pos_label.setText(tr("x {0}  y {1}   zone {2}").format(M.snap(sp.x()), M.snap(sp.y()), M.location(self.project, fi, sp.x(), sp.y())))

    # ---- simulation
    def toggle_sim(self):
        if self.sim:
            self.stop_sim()
        else:
            self.start_sim()

    def start_sim(self):
        self.set_mode("select")
        self.clear_all_selection()
        errs = checks.run(self.project)
        try:
            self.sim = SIM.Simulator(self.project)
        except Exception as ex:
            QMessageBox.critical(self, APP_NAME, tr("Simulation impossible :\n{0}").format(ex))
            self.sim = None
            return
        self.static_errs = [e for e in errs if e.sev == "error"]
        self.sim_err_ids = set()
        self.sim_version = -1
        self.mode = "sim"; self.update_fix_button()
        for i in range(self.tabs.count()):
            v = self.view(i)
            v.setDragMode(QGraphicsView.NoDrag)
            v.viewport().setCursor(Qt.ArrowCursor)
        for a in self.edit_actions:
            a.setEnabled(False)
        self.library.setEnabled(False)
        self.a_sim.setText(tr("■ Arrêter la simulation"))
        self.sim_btn.setStyleSheet("QToolButton{background:#C62828;color:white;font-weight:bold;padding:5px 14px;"
                                   "border-radius:4px} QToolButton:hover{background:#A31F1F}")
        self.status.showMessage(tr("SIMULATION : clique sur les boutons, interrupteurs, disjoncteurs, prises et bobines (forçage). "
                                "F5 pour arrêter."))
        self.props.refresh()
        self.right_tabs.setCurrentWidget(self.meas)
        self.last_tick = time.perf_counter()
        self.timer.start(33)
        self.tick()

    def stop_sim(self):
        if not self.sim:
            return
        self.sim = None
        self.mode = "select"; self.update_fix_button()
        self.hover_id = None
        for a in self.edit_actions:
            a.setEnabled(True)
        self.a_undo.setEnabled(self.hpos > 0)
        self.a_redo.setEnabled(self.hpos < len(self.history) - 1)
        self.library.setEnabled(True)
        self.a_sim.setText(tr("▶ Démarrer la simulation"))
        self.sim_btn.setStyleSheet("QToolButton{background:#1E9E3C;color:white;font-weight:bold;padding:5px 14px;"
                                   "border-radius:4px} QToolButton:hover{background:#178232}")
        self.set_mode("select")
        self.meas.reset()
        self.right_tabs.setCurrentWidget(self.props)
        self.props.refresh()
        for i in range(self.tabs.count()):
            self.scene(i).update()
        self.status.showMessage(tr("Simulation arrêtée."), 3000)

    def toggle_electrons(self):
        self.show_electrons = self.a_elec.isChecked()
        self.status.showMessage(tr("Points animés : sens réel des électrons (du − vers le +).") if self.show_electrons
                                else tr("Points animés : sens conventionnel du courant (du + vers le −)."), 5000)
        self.scene().update()

    def after_sim_action(self):
        self.refresh_sim_errors()
        self.scene().update()

    def tick(self):
        now = time.perf_counter()
        dt = min(0.1, now - self.last_tick)
        self.last_tick = now
        self.blink = (now * 2.5) % 1 < 0.6
        if self.sim:
            try:
                self.sim.update(dt)
            except Exception as ex:
                self.stop_sim()
                QMessageBox.critical(self, APP_NAME, tr("Erreur de simulation :\n{0}").format(ex))
                return
            self.refresh_sim_errors()
            self.meas.update_values()
        elif now > self.flash_until:
            self.timer.stop()
            self.flash_ids = set()
        sc = self.scene()
        if sc:
            sc.update()

    def refresh_sim_errors(self):
        sim = self.sim
        if not sim:
            return
        ids = set()
        for e in sim.live:
            ids.update(e.els); ids.update(e.wires)
        for e in sim.events:
            if sim.time - getattr(e, "time", 0) < 6:
                ids.update(e.els)
        self.sim_err_ids = ids
        if sim.version != self.sim_version:
            self.sim_version = sim.version
            self.set_errors(sim.errors() + self.static_errs, tr("Simulation"))
            if sim.errors():
                self.err_dock.raise_()


# ---------------------------------------------------------------- rapports

class ReportsDialog(QDialog):
    def __init__(self, win):
        super().__init__(win)
        self.setWindowTitle(tr("Nomenclature et plan de bornes"))
        self.resize(1000, 600)
        lay = QVBoxLayout(self)
        tabs = QTabWidget()
        lay.addWidget(tabs)
        p = win.project
        self.win = win
        for title, (header, rows), fname in (
                (tr("Liste du matériel (détaillée)"), reports.bom_detail(p), "nomenclature_detaillee.csv"),
                (tr("Liste du matériel (groupée)"), reports.bom_grouped(p), "nomenclature_groupee.csv"),
                (tr("Plan de bornes"), reports.terminal_plan(p), "plan_de_bornes.csv")):
            w = QWidget()
            v = QVBoxLayout(w)
            t = QTableWidget(len(rows), len(header))
            t.setHorizontalHeaderLabels(header)
            t.setEditTriggers(QAbstractItemView.NoEditTriggers)
            t.setAlternatingRowColors(True)
            for i, r in enumerate(rows):
                for j, val in enumerate(r):
                    t.setItem(i, j, QTableWidgetItem(str(val)))
            t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
            t.horizontalHeader().setStretchLastSection(True)
            v.addWidget(t)
            if not rows:
                v.addWidget(QLabel(tr("Aucune ligne : ajoute des éléments (ou des bornes -X pour le plan de bornes).")))
            b = QPushButton(tr("Exporter en CSV (Excel)…"))
            b.clicked.connect(lambda _, h=header, r=rows, fn=fname: self.export(h, r, fn))
            v.addWidget(b, alignment=Qt.AlignRight)
            tabs.addTab(w, f"{title} ({len(rows)})")

    def export(self, header, rows, fname):
        path, _ = QFileDialog.getSaveFileName(self, tr("Exporter en CSV"), os.path.join(self.win.default_dir(), fname),
                                              tr("CSV (*.csv)"))
        if path:
            reports.write_csv(path, header, rows)
            QMessageBox.information(self, tr("Export"), tr("Fichier créé :\n{0}").format(path))


HELP_TEXT = tr("""DESSINER
• Bibliothèque (à gauche) : clique sur un symbole puis clique sur le folio, ou fais-le glisser.
• Fil (W) : clique sur une borne, à chaque coude, puis sur la borne d'arrivée.
  Terminer sur un fil existant crée une jonction (point noir).
• Sélection (S) : clic, Ctrl+clic, ou cadre. Glisse pour déplacer (les fils suivent).
  Sur un fil sélectionné : glisse un segment pour le décaler, ou une extrémité pour la rebrancher.
• Les appareils ne se chevauchent jamais (seuls les fils se croisent) : un symbole posé, collé ou déplacé
  sur un autre va à la place libre la plus proche ou s'arrête contre lui.
• R : pivoter · M : miroir · flèches : décaler · Suppr : effacer
• Ctrl+C / Ctrl+X / Ctrl+V / Ctrl+D : copier, couper, coller, dupliquer
• Ctrl+Z / Ctrl+Y : annuler / rétablir · molette : zoom · bouton du milieu : déplacer la vue · F : tout voir
• Petits cercles rouges : bornes non raccordées.

REPÈRES ET RENVOIS
• Les contacts (catégorie « Contacts ») portent le même repère que leur bobine (ex. KM1).
  Les références croisées s'affichent automatiquement sous la bobine et sous chaque contact.
• Renvois de folio (comme QElectroTech) : un « Renvoi folio suivant » (le circuit part vers un autre folio) se lie à un seul « Renvoi folio précédent » (le circuit arrive d'un autre folio) portant le même nom ; ils sont reliés électriquement. Chacun affiche la position de l'autre (« → /2-1A », « ← /1-17C »). Un folio précédent posé prend automatiquement le nom du dernier folio suivant resté seul. Le sens se change dans les propriétés (« Sens »). Les anciens renvois sont convertis à l'ouverture.
• Textes lisibles : repères, références croisées, numéros de fils et textes libres se placent tout seuls pour ne jamais se chevaucher ni recouvrir un symbole. Un texte éloigné de sa place est relié à son élément par un trait pointillé gris.
• Double-clic sur une référence de folio en bleu (« /3.B2 », « → /2.C4 ») ou sur un renvoi : ouvre le folio visé et montre l'élément (bobine, contact ou renvoi correspondant).

SIMULATION (F5)
• Clique sur les boutons (maintenir), interrupteurs, sélecteurs, disjoncteurs, prises (brancher un appareil).
• Clic sur une bobine = forçage (comme si un automate la commandait) ; nouveau clic pour la relâcher.
• Couleurs : L1 marron, L2 noir, L3 gris, N bleu, PE vert/jaune, 24 V rouge/bleu foncé, hors tension gris clair.
• Points animés = courant : JAUNES en alternatif (AC), ils font un va-et-vient sur place (50 Hz montrés au ralenti, décalés d'un tiers entre L1, L2 et L3) ; BLEUS en continu (DC, après une alimentation 24 V), ils avancent régulièrement du + vers le −.
• Menu Simulation > « Montrer le sens réel des électrons » : les électrons vont du − vers le +, à l'inverse du sens conventionnel. Les erreurs clignotent en rouge et sont listées en bas.
• Un disjoncteur déclenché se réarme d'un clic. Un appareil grillé se remplace d'un clic.

OUTILS
• F7 : vérifier le schéma · F8 : nomenclature et plan de bornes (export CSV)
• Erreurs marquées 🔧 : sélectionne-la puis « Automatic Change » (ou double-clic) : le programme propose une correction, et l'applique sur le plan si tu acceptes. Ctrl+Z l'annule.
• Fichier : export PDF de tous les folios, image PNG, impression.
• Outils > Éditeur de symboles : crée tes propres symboles.

QELECTROTECH
• Fichier > Ouvrir accepte aussi les fichiers .qet (le fichier d'origine n'est jamais modifié).
• Les dessins sont repris tels quels ; les symboles reconnus (bobines, contacts, boutons, voyants,
  disjoncteurs, moteurs…) deviennent simulables. Les tensions des bobines sont déduites du circuit.
• « Enregistrer » crée une copie .elec à côté du fichier .qet.""")
