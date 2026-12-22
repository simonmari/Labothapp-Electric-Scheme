# -*- coding: utf-8 -*-
"""Placement automatique des textes des éléments (repère, fonction, références croisées) :
aucun texte ne doit en chevaucher un autre ni recouvrir un symbole ; les fils sont évités autant que possible."""
import model as M

CELL = 40
HARD = 1_000_000
WIRE_PEN = 400


class Grid:
    """Index spatial simple : rectangles (x0, y0, x1, y1) rangés par cases."""

    def __init__(self):
        self.cells = {}

    def _keys(self, r):
        for cx in range(int(r[0] // CELL), int(r[2] // CELL) + 1):
            for cy in range(int(r[1] // CELL), int(r[3] // CELL) + 1):
                yield cx, cy

    def add(self, r, tag):
        item = (r, tag)
        for k in self._keys(r):
            self.cells.setdefault(k, []).append(item)

    def query(self, r):
        seen, out = set(), []
        for k in self._keys(r):
            for item in self.cells.get(k, ()):
                if id(item) not in seen:
                    seen.add(id(item))
                    out.append(item)
        return out


def inter(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def place(blocks, obstacles, wires, page):
    """blocks : [(clé, corps (x0,y0,x1,y1), largeur, hauteur, propre_obstacle[, "free"])] ;
    « free » : texte libre (note) qui reste à sa place si possible, sinon se décale le moins possible ;
    obstacles : [rect] fixes (symboles, numéros de fils, notes) ; wires : [rect fin] ;
    page : zone autorisée. Renvoie {clé: (x, y)} coin haut-gauche du bloc de texte."""
    g = Grid()
    for i, r in enumerate(obstacles):
        g.add(r, ("obs", i))
    for r in wires:
        g.add(r, ("wire", None))
    out = {}
    # textes libres d'abord (ils gardent leur place si possible), puis les blocs les plus grands, de haut en bas
    mode = lambda b: b[5] if len(b) > 5 else "label"
    rank = {"free": 0, "cands": 1, "label": 2}
    order = sorted(blocks, key=lambda b: (rank[mode(b)], -(b[2] * b[3]), b[1][1], b[1][0]))
    for blk in order:
        key, body, w, h, own = blk[:5]
        free = mode(blk) == "free"
        fixed = blk[6] if mode(blk) == "cands" else None   # positions imposées (numéro le long de son fil)
        if w <= 0 or h <= 0:
            out[key] = (body[2] + 5, (body[1] + body[3]) / 2 - h / 2)
            continue
        x0, y0, x1, y1 = body
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        gap = 5
        default = (x0, y0) if (free or fixed) else (x1 + gap, cy - h / 2)

        def cost(x, y):
            r = (x, y, x + w, y + h)
            c = abs(x - default[0]) + abs(y - default[1])
            if r[0] < page[0] or r[1] < page[1] or r[2] > page[2] or r[3] > page[3]:
                c += HARD
            for rr, tag in g.query(r):
                if not inter(r, rr):
                    continue
                if tag[0] == "wire":
                    c += 30 if free else WIRE_PEN
                elif tag != ("obs", own):
                    c += HARD
            return c

        best = None
        if free:
            cands = [default]
            for d in range(4, 241, 4):
                for dx, dy in ((0, -1), (0, 1), (1, 0), (-1, 0), (1, -1), (-1, -1), (1, 1), (-1, 1)):
                    cands.append((x0 + dx * d, y0 + dy * d * 0.6))
        elif fixed:
            cands = list(fixed)
        else:
            cands = None
        cands = cands or [default, (x1 + gap, y0), (x1 + gap, y1 - h), (x0 - gap - w, cy - h / 2),
                 (cx - w / 2, y0 - gap - h), (cx - w / 2, y1 + gap)]
        for d in (range(6, 181, 6) if not (free or fixed) else ()):
            cands += [(x1 + gap, cy - h / 2 - d), (x1 + gap, cy - h / 2 + d),
                      (x0 - gap - w, cy - h / 2 - d), (x0 - gap - w, cy - h / 2 + d),
                      (cx - w / 2 - d, y0 - gap - h), (cx - w / 2 + d, y0 - gap - h),
                      (cx - w / 2 - d, y1 + gap), (cx - w / 2 + d, y1 + gap),
                      (x1 + gap + d, cy - h / 2), (x0 - gap - w - d, cy - h / 2)]
        for i, (x, y) in enumerate(cands):
            c = cost(x, y)
            if best is None or c < best[0]:
                best = (c, (x, y))
            if i == 0 and c < WIRE_PEN:
                break        # place habituelle libre : on n'y touche pas
            if best[0] < 1:
                break
        x, y = best[1]
        out[key] = (x, y)
        g.add((x - 1, y - 1, x + w + 1, y + h + 1), ("txt", key))
    return out


def page_rect():
    return (M.MARGIN + 2, M.MARGIN + 2, M.FOLIO_W - M.MARGIN - 2, M.FOLIO_H - M.MARGIN - M.CART_H - 2)
