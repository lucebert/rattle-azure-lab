"""Generates the high-resolution figures for the canvas display, as material masks.

Each figure is drawn from smooth shapes into a grid of material letters ('.' is empty).
The page shades them (edges, moonlight, the lantern) and sets them in glyphs, so a mask
holds only what each point is made of. Run it to print the Rattle constants for art.rt:

    python3 tools/figures.py > /tmp/art.txt
"""
import math

class Canvas:
    """Shapes are given in design units; the grid has `k` points per unit."""
    def __init__(self, w, h, k=1):
        self.k = k
        self.w, self.h = w * k, h * k
        self.c = [['.'] * self.w for _ in range(self.h)]

    def fill(self, inside, k, only=None):
        for y in range(self.h):
            for x in range(self.w):
                if inside((x + 0.5) / self.k, (y + 0.5) / self.k) and (only is None or self.c[y][x] in only):
                    self.c[y][x] = k

    def ellipse(self, cx, cy, rx, ry, k, only=None, angle=0.0):
        ca, sa = math.cos(angle), math.sin(angle)
        def inside(x, y):
            dx, dy = x - cx, y - cy
            u, v = dx * ca + dy * sa, -dx * sa + dy * ca
            return (u / rx) ** 2 + (v / ry) ** 2 <= 1
        self.fill(inside, k, only)

    def poly(self, pts, k, only=None):
        def inside(x, y):
            n, odd = len(pts), False
            for i in range(n):
                (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
                if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
                    odd = not odd
            return odd
        self.fill(inside, k, only)

    def line(self, a, b, r, k, only=None):
        (ax, ay), (bx, by) = a, b
        def inside(x, y):
            vx, vy = bx - ax, by - ay
            t = max(0, min(1, ((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy)))
            return (x - ax - t * vx) ** 2 + (y - ay - t * vy) ** 2 <= r * r
        self.fill(inside, k, only)

    def rows(self):
        out = [''.join(r) for r in self.c]
        while out and set(out[0]) == {'.'}:
            out.pop(0)
        return out


def mio(step):
    """Mio as a dark wandering samurai, three-quarter view facing right: 96 x 152 units, 2
    points a unit.

    A wide straw sugegasa pulled low hides her face; only the shade under it shows. A long
    charcoal robe falls to the ground and hides her feet, its hem swinging with her steps; a
    red scarf streams behind with her ponytail; a long katana through the gold obi; the lantern
    on its pole.
    """
    c = Canvas(96, 152, 2)
    s = 2 if step else -2
    # Behind everything: the scarf's long tails and the ponytail, flying back.
    c.poly([(42, 52), (46, 58), (30, 64), (14, 72), (2, 78), (6, 72), (20, 64), (32, 56)], 'F')
    c.poly([(40, 56), (44, 60), (28, 70), (16, 80), (8, 86), (12, 78), (24, 68)], 'F')
    c.poly([(36, 36), (42, 40), (34, 54), (22, 66), (14, 70), (20, 60), (28, 48)], 'h')
    # The katana's scabbard, long, sweeping back from the hip.
    c.line((62, 86), (6, 106), 2.0, 'K')
    c.line((8, 105), (4, 106.5), 2.2, 'u')
    # The robe: from the shoulders to the ground, wide at the hem, flaring back behind her.
    c.poly([(32, 52), (56, 52), (60, 74), (64, 110), (70, 140 + s / 2), (72, 148), (52, 150),
            (30, 150), (12, 148), (6, 142), (16, 116), (24, 80)], 'C')
    # The hem's fold, which swings with each step.
    c.line((40 + s, 112), (38 + 2 * s, 148), 0.6, 'G', only='C')
    c.line((56 - s, 114), (60 - s, 148), 0.6, 'G', only='C')
    c.poly([(12, 146), (72, 146), (72, 150), (12, 150)], 'l', only='C')
    # A white crest on the back.
    c.ellipse(26, 70, 3.2, 3.2, 'w', only='C')
    c.ellipse(26, 70, 1.6, 1.6, 'C', only='w')
    # Far sleeve, wide, its red lining at the cuff.
    c.poly([(30, 56), (40, 54), (42, 78), (38, 108), (24, 112), (20, 102), (24, 80)], 'C')
    c.poly([(22, 106), (38, 104), (38, 108), (24, 112)], 'l')
    # The red kimono showing at the chest, closed by the gold obi.
    c.poly([(40, 54), (54, 54), (56, 72), (56, 80), (38, 80), (38, 66)], 'R')
    c.poly([(36, 78), (60, 78), (61, 90), (35, 90)], 'o', only='RC')
    c.line((36, 84), (61, 84), 0.7, 'c', only='o')
    c.ellipse(63, 83, 1.5, 3.4, 'u')
    c.line((64, 82), (79, 75), 1.6, 'j')
    c.ellipse(79.5, 74.8, 1.3, 1.3, 'u')
    # Collar, and the scarf wound at the neck.
    c.line((43, 56), (47, 68), 1.4, 'w')
    c.line((52, 56), (46, 68), 1.4, 'w')
    c.ellipse(46, 52, 10, 4.6, 'F')
    # Near arm in the robe's sleeve, lined red, the hand on the pole.
    c.poly([(50, 54), (58, 56), (67, 74), (63, 80), (54, 72)], 'C')
    c.poly([(54, 72), (67, 74), (66, 98), (57, 102), (51, 92)], 'C')
    c.poly([(56, 98), (66, 94), (66, 98), (57, 102)], 'l')
    c.ellipse(67, 77, 3.0, 2.8, 'd')
    # The pole and the lantern hanging from its tip.
    c.line((65, 80), (88, 54), 1.0, 'n')
    sway = 1 if step else 0
    c.line((88, 54), (88 + sway, 66), 0.55, 'n')
    lx, ly = 88 + sway, 78
    c.ellipse(lx, ly, 7.0, 10.5, 'L')
    for k in range(-2, 3):
        c.line((lx - 7, ly + k * 4), (lx + 7, ly + k * 4), 0.45, 'x', only='L')
    c.poly([(lx - 5, ly - 12.5), (lx + 5, ly - 12.5), (lx + 5, ly - 9.5), (lx - 5, ly - 9.5)], 'x')
    c.poly([(lx - 5, ly + 9.5), (lx + 5, ly + 9.5), (lx + 5, ly + 12.5), (lx - 5, ly + 12.5)], 'x')
    c.ellipse(lx, ly + 1, 2.8, 4.2, 'y', only='Lx')
    # The head, all in the hat's shade: no face shows, only the jaw's edge and the hair.
    c.poly([(42, 42), (50, 42), (50, 54), (42, 54)], 'v')
    c.ellipse(46, 40, 10, 10, 'v')
    c.ellipse(36, 38, 8, 8, 'h')
    # The sugegasa: wide, pulled low over the face, woven, with a red band.
    c.poly([(46, 6), (86, 34), (80, 38), (46, 38), (14, 36), (8, 32)], 'k')
    c.ellipse(47, 35, 40, 4.2, 'k', angle=0.06)
    for k in range(-6, 7):
        c.line((46, 7), (47 + k * 6.4, 36 + k * 0.3), 0.3, 'q', only='k')
    c.line((28, 24), (64, 26), 1.0, 'a', only='kq')
    # Under the brim, the deepest shade.
    c.line((48, 49), (54, 46), 0.5, 'd', only='v')
    return c.rows()


def kon(step):
    """Kon, the white fox spirit, facing right, its tail a blue flame: 84 x 60 units, 2 points
    a unit."""
    c = Canvas(84, 60, 2)
    s = 1 if step else 0
    # The tail, rising behind, ending in spirit fire.
    c.poly([(26, 34), (14, 28), (6, 14), (8, 2), (16, 10), (22, 20), (30, 28)], 'w')
    c.ellipse(14, 20, 9, 7, 'w', angle=0.9)
    c.ellipse(9, 9, 7, 8, 'w')
    c.ellipse(8, 6, 6, 6, 'T')
    c.poly([(3, 6), (6, -2), (10, 4), (13, -1), (13, 8)], 'T')
    # Legs: the far pair first, then the near pair, swapped mid-step.
    legs = ((28, 36), (58, 36)) if not step else ((32, 36), (54, 36))
    for i, (lx, ly) in enumerate(legs):
        c.poly([(lx - 3, ly), (lx + 3, ly), (lx + 2 + (2 if i == s else -2), 56), (lx - 2 + (2 if i == s else -2), 56)], 'w')
        c.ellipse(lx + (2 if i == s else -2), 57, 3, 1.6, 'n')
    # Body.
    c.ellipse(44, 34, 20, 10, 'w')
    c.ellipse(60, 30, 9, 9, 'w')
    # Head, snout, ears.
    c.ellipse(66, 20, 9, 8, 'w')
    c.poly([(70, 18), (82, 22), (72, 26)], 'w')
    c.ellipse(81, 22, 1.4, 1.4, 'n')
    c.poly([(60, 14), (62, 2), (67, 12)], 'w')
    c.poly([(67, 13), (71, 3), (73, 14)], 'w')
    c.poly([(62, 12), (62.5, 5), (65, 12)], 'r')
    # Spirit markings, red, and the eye.
    c.line((66, 17), (72, 19), 0.8, 'r')
    c.ellipse(69, 20, 1.6, 1.2, 'e')
    c.line((40, 28), (48, 26), 0.8, 'r', only='w')
    return c.rows()


def emit(name, rows):
    out = [f'pub const {name}: [&[u8]; {len(rows)}] = [']
    out += [f'    b"{r}",' for r in rows]
    out.append('];')
    return '\n'.join(out)


if __name__ == '__main__':
    print('// Generated by tools/figures.py: the figures of the canvas display, as material masks.')
    print('// The page shades them and sets them in glyphs; see web/index.html.')
    print()
    for name, rows in (('MIO_HI_A', mio(False)), ('MIO_HI_B', mio(True)), ('KON_HI_A', kon(False)), ('KON_HI_B', kon(True))):
        print(emit(name, rows))
        print()
