# -*- coding: utf-8 -*-
"""Éditeur de symboles personnels : traits, rectangles, cercles, textes et bornes."""
import copy
import math

from PyQt5.QtCore import Qt, QPointF, QRectF
from PyQt5.QtGui import QPainter, QPen, QColor
from PyQt5.QtWidgets import (QDialog, QWidget, QHBoxLayout, QVBoxLayout, QListWidget, QPushButton, QFormLayout,
                             QLineEdit, QComboBox, QLabel, QInputDialog, QMessageBox, QButtonGroup, QToolButton,
                             QListWidgetItem)

import symbols as S
from gui import draw_prims, symbol_icon
from i18n import tr

SCALE = 4
HALF = 80  # zone de dessin : -80..80


class Canvas(QWidget):
    def __init__(self, ed):
        super().__init__()
        self.ed = ed
        self.setMinimumSize(2 * HALF * SCALE + 2, 2 * HALF * SCALE + 2)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.StrongFocus)
        self.start = None
        self.cur = None
        self.sel = None  # ("g", i) ou ("t", i)

    def to_local(self, pos, step=5):
        x = (pos.x() - self.width() / 2) / SCALE
        y = (pos.y() - self.height() / 2) / SCALE
        return [round(x / step) * step, round(y / step) * step]

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), Qt.white)
        cx, cy = self.width() / 2, self.height() / 2
        for v in range(-HALF, HALF + 1, 5):
            col = QColor("#C8CDD3") if v % 10 == 0 else QColor("#EEF0F2")
            if v == 0:
                col = QColor("#8CA0C0")
            p.setPen(QPen(col, 1))
            p.drawLine(QPointF(cx + v * SCALE, cy - HALF * SCALE), QPointF(cx + v * SCALE, cy + HALF * SCALE))
            p.drawLine(QPointF(cx - HALF * SCALE, cy + v * SCALE), QPointF(cx + HALF * SCALE, cy + v * SCALE))
        p.translate(cx, cy)
        p.scale(SCALE, SCALE)
        sym = self.ed.sym
        draw_prims(p, sym["g"], {"open", "a"}, "#000000", 1.4)
        if self.sel and self.sel[0] == "g" and self.sel[1] < len(sym["g"]):
            draw_prims(p, [sym["g"][self.sel[1]]], {"open", "a"}, "#1060D0", 2.4)
        for i, (name, x, y, d) in enumerate(sym["t"]):
            sel = self.sel == ("t", i)
            p.setPen(QPen(QColor("#1060D0" if sel else "#D00000"), 0.8))
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(QPointF(x, y), 2.5, 2.5)
            f = p.font(); f.setPixelSize(5); p.setFont(f)
            p.drawText(QPointF(x + 3, y - 3), name)
        if self.start and self.cur:
            prim = self.make(self.start, self.cur)
            if prim:
                draw_prims(p, [prim], set(), "#1060D0", 1.2)

    def make(self, a, b):
        tool = self.ed.tool
        if tool == "line" and a != b:
            return S.L(a[0], a[1], b[0], b[1])
        if tool == "rect" and a[0] != b[0] and a[1] != b[1]:
            return S.R(min(a[0], b[0]), min(a[1], b[1]), abs(a[0] - b[0]), abs(a[1] - b[1]))
        if tool == "circle":
            r = round(math.hypot(b[0] - a[0], b[1] - a[1]))
            return S.C(a[0], a[1], r) if r > 0 else None
        return None

    def mousePressEvent(self, e):
        tool = self.ed.tool
        pt = self.to_local(e.pos())
        sym = self.ed.sym
        if tool in ("line", "rect", "circle"):
            self.start, self.cur = pt, pt
        elif tool == "text":
            t, ok = QInputDialog.getText(self, tr("Texte"), tr("Texte du symbole :"))
            if ok and t.strip():
                sym["g"].append(S.T(pt[0], pt[1], t.strip(), 8))
        elif tool == "terminal":
            pt = self.to_local(e.pos(), 10)
            if any([x, y] == pt for _, x, y, _ in sym["t"]):
                return
            name, ok = QInputDialog.getText(self, tr("Borne"), tr("Nom de la borne :"), text=str(len(sym["t"]) + 1))
            if ok and name.strip():
                x, y = pt
                d = ("E" if x > 0 else "W") if abs(x) > abs(y) else ("S" if y > 0 else "N")
                sym["t"].append([name.strip(), x, y, d])
        else:
            self.sel = self.pick(self.to_local(e.pos(), 1))
        self.update()
        self.ed.changed()

    def mouseMoveEvent(self, e):
        if self.start:
            self.cur = self.to_local(e.pos())
            self.update()

    def mouseReleaseEvent(self, e):
        if self.start:
            prim = self.make(self.start, self.to_local(e.pos()))
            if prim:
                self.ed.sym["g"].append(prim)
            self.start = self.cur = None
            self.update()
            self.ed.changed()

    def pick(self, pt):
        sym = self.ed.sym
        best, bd = None, 4
        for i, (_, x, y, _) in enumerate(sym["t"]):
            d = math.hypot(x - pt[0], y - pt[1])
            if d < bd:
                best, bd = ("t", i), d
        for i, g in enumerate(sym["g"]):
            d = 99
            if g[0] == "L":
                d = seg_dist(pt, g[1:3], g[3:5])
            elif g[0] == "R":
                x, y, w, h = g[1:5]
                d = min(seg_dist(pt, a, b) for a, b in (((x, y), (x + w, y)), ((x + w, y), (x + w, y + h)),
                                                         ((x + w, y + h), (x, y + h)), ((x, y + h), (x, y))))
            elif g[0] == "C":
                d = abs(math.hypot(pt[0] - g[1], pt[1] - g[2]) - g[3])
            elif g[0] in ("T", "A", "O", "P"):
                d = math.hypot(pt[0] - g[1], pt[1] - g[2]) if g[0] != "P" else 99
            if d < bd:
                best, bd = ("g", i), d
        return best

    def keyPressEvent(self, e):
        if e.key() in (Qt.Key_Delete, Qt.Key_Backspace) and self.sel:
            kind, i = self.sel
            lst = self.ed.sym["g"] if kind == "g" else self.ed.sym["t"]
            if i < len(lst):
                del lst[i]
            self.sel = None
            self.update()
            self.ed.changed()


def seg_dist(p, a, b):
    ax, ay, bx, by = a[0], a[1], b[0], b[1]
    L = (bx - ax) ** 2 + (by - ay) ** 2
    t = 0 if L == 0 else max(0, min(1, ((p[0] - ax) * (bx - ax) + (p[1] - ay) * (by - ay)) / L))
    return math.hypot(p[0] - (ax + t * (bx - ax)), p[1] - (ay + t * (by - ay)))


class SymbolEditor(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("Éditeur de symboles personnels"))
        self.data = S.load_custom()
        self.tool = "line"
        self.dirty = False
        self.sym = self.blank()
        lay = QHBoxLayout(self)

        left = QVBoxLayout()
        left.addWidget(QLabel(tr("Mes symboles")))
        self.list = QListWidget()
        self.list.itemClicked.connect(self.open_item)
        left.addWidget(self.list)
        b = QPushButton(tr("Nouveau symbole")); b.clicked.connect(self.new); left.addWidget(b)
        b = QPushButton(tr("Supprimer ce symbole")); b.clicked.connect(self.delete); left.addWidget(b)
        lay.addLayout(left, 1)

        mid = QVBoxLayout()
        tools = QHBoxLayout()
        self.group = QButtonGroup(self)
        for key, text in (("select", tr("Sélection")), ("line", tr("Trait")), ("rect", tr("Rectangle")), ("circle", tr("Cercle")),
                          ("text", tr("Texte")), ("terminal", tr("Borne"))):
            tb = QToolButton()
            tb.setText(text)
            tb.setCheckable(True)
            tb.setChecked(key == self.tool)
            tb.clicked.connect(lambda _, k=key: self.set_tool(k))
            self.group.addButton(tb)
            tools.addWidget(tb)
        undo = QToolButton(); undo.setText(tr("Effacer le dernier trait")); undo.clicked.connect(self.undo_last)
        tools.addWidget(undo)
        mid.addLayout(tools)
        self.canvas = Canvas(self)
        mid.addWidget(self.canvas)
        mid.addWidget(QLabel(tr("Grille : 5 unités. Les bornes se placent sur la grille de 10 (là où les fils "
                             "s'accrochent).\nSélection + Suppr pour effacer un élément.")))
        lay.addLayout(mid, 3)

        right = QFormLayout()
        self.f_name = QLineEdit(); right.addRow(tr("Nom"), self.f_name)
        self.f_prefix = QLineEdit(); right.addRow(tr("Préfixe du repère"), self.f_prefix)
        self.f_beh = QComboBox()
        for k, lab in S.CUSTOM_BEHAVIOURS:
            self.f_beh.addItem(tr(lab), k)
        right.addRow(tr("Simulation"), self.f_beh)
        self.f_V = QComboBox(); self.f_V.setEditable(True); self.f_V.addItems(["12", "24", "48", "230", "400"])
        right.addRow(tr("Tension (V)"), self.f_V)
        self.f_P = QLineEdit("60"); right.addRow(tr("Puissance (W)"), self.f_P)
        save = QPushButton(tr("Enregistrer le symbole"))
        save.setStyleSheet("font-weight:bold;padding:6px")
        save.clicked.connect(self.save)
        right.addRow(save)
        close = QPushButton(tr("Fermer")); close.clicked.connect(self.close)
        right.addRow(close)
        wr = QWidget(); wr.setLayout(right); wr.setMinimumWidth(340)
        lay.addWidget(wr)
        self.fill_list()
        self.load_fields()

    def blank(self):
        return {"id": None, "name": "", "prefix": "X", "behaviour": "aucun", "V": "230", "P": "60",
                "g": [], "t": []}

    def set_tool(self, k):
        self.tool = k
        self.canvas.sel = None
        self.canvas.update()

    def changed(self):
        self.dirty = True

    def undo_last(self):
        if self.sym["g"]:
            self.sym["g"].pop()
            self.canvas.update()

    def fill_list(self):
        self.list.clear()
        for c in self.data:
            it = QListWidgetItem(c["name"])
            it.setData(Qt.UserRole, c["id"])
            try:
                it.setIcon(symbol_icon(S.custom_to_symbol(c)))
            except Exception:
                pass
            self.list.addItem(it)

    def load_fields(self):
        s = self.sym
        self.f_name.setText(s["name"])
        self.f_prefix.setText(s.get("prefix", "X"))
        i = self.f_beh.findData(s.get("behaviour", "aucun"))
        self.f_beh.setCurrentIndex(max(0, i))
        self.f_V.setCurrentText(str(s.get("V", "230")))
        self.f_P.setText(str(s.get("P", "60")))
        self.canvas.sel = None
        self.canvas.update()
        self.dirty = False

    def ask_discard(self):
        return not self.dirty or QMessageBox.question(self, tr("Symbole"), tr("Abandonner les modifications en cours ?")) \
            == QMessageBox.Yes

    def new(self):
        if self.ask_discard():
            self.sym = self.blank()
            self.load_fields()

    def open_item(self, it):
        if not self.ask_discard():
            return
        sid = it.data(Qt.UserRole)
        for c in self.data:
            if c["id"] == sid:
                self.sym = copy.deepcopy(c)
                self.load_fields()

    def delete(self):
        it = self.list.currentItem()
        if not it:
            return
        if QMessageBox.question(self, tr("Symbole"), tr("Supprimer « {0} » ? Les schémas qui l'utilisent "
                                                  "afficheront un symbole inconnu.").format(it.text())) != QMessageBox.Yes:
            return
        sid = it.data(Qt.UserRole)
        self.data = [c for c in self.data if c["id"] != sid]
        S.save_custom(self.data)
        self.fill_list()
        if self.sym.get("id") == sid:
            self.sym = self.blank()
            self.load_fields()

    def save(self):
        s = self.sym
        s["name"] = self.f_name.text().strip()
        s["prefix"] = self.f_prefix.text().strip().lstrip("-") or "X"
        s["behaviour"] = self.f_beh.currentData()
        s["V"] = self.f_V.currentText().strip() or "230"
        s["P"] = self.f_P.text().strip() or "60"
        if not s["name"]:
            QMessageBox.warning(self, tr("Symbole"), tr("Donne un nom au symbole."))
            return
        if not s["g"] and not s["t"]:
            QMessageBox.warning(self, tr("Symbole"), tr("Le symbole est vide : dessine-le d'abord."))
            return
        if s["behaviour"] != "aucun" and len(s["t"]) < 2:
            QMessageBox.warning(self, tr("Symbole"), tr("Ce comportement demande au moins 2 bornes."))
            return
        if not s["id"]:
            n = 1
            ids = {c["id"] for c in self.data}
            while f"perso_{n}" in ids:
                n += 1
            s["id"] = f"perso_{n}"
            self.data.append(copy.deepcopy(s))
        else:
            self.data = [copy.deepcopy(s) if c["id"] == s["id"] else c for c in self.data]
        S.save_custom(self.data)
        self.fill_list()
        self.dirty = False
        QMessageBox.information(self, tr("Symbole"), tr("« {0} » enregistré dans la catégorie « Mes symboles ».").format(s['name']))

    def closeEvent(self, e):
        if self.ask_discard():
            e.accept()
        else:
            e.ignore()
