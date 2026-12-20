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
    """Mio as a wandering samurai, three-quarter view facing right: 96 x 152 units, 2 points
    a unit.

    A dark figure with one warm accent: a wide straw sugegasa tilted low over her eyes, a long
    charcoal haori flaring back in the wind, a red scarf streaming behind, crimson at the
    chest, slate hakama, a long katana through the obi, and the lantern on its pole.
    """
    c = Canvas(96, 152, 2)
    s = 1 if step else 0
    # Behind everything: the scarf's long tails and the ponytail, flying back.
    c.poly([(42, 46), (46, 52), (30, 58), (14, 66), (2, 72), (6, 66), (20, 58), (32, 50)], 'F')
    c.poly([(40, 50), (44, 54), (28, 64), (16, 74), (8, 80), (12, 72), (24, 62)], 'F')
    c.poly([(36, 26), (42, 30), (34, 44), (22, 56), (14, 60), (20, 50), (28, 38)], 'h')
    # The katana's scabbard, long, sweeping back from the hip.
    c.line((62, 84), (6, 104), 2.0, 'K')
    c.line((8, 103), (4, 104.5), 2.2, 'u')
    # The haori: a long coat from the shoulders, its back hem flaring out behind her.
    c.poly([(30, 48), (54, 48), (58, 70), (60, 112), (52, 120), (30, 124), (14, 126), (4, 120),
            (16, 100), (22, 76)], 'C')
    # A white crest on the coat's back.
    c.ellipse(24, 64, 3.2, 3.2, 'w', only='C')
    c.ellipse(24, 64, 1.6, 1.6, 'C', only='w')
    # Far sleeve, wide, with a red lining at the cuff.
    c.poly([(28, 52), (38, 50), (40, 74), (36, 106), (22, 110), (18, 100), (22, 76)], 'C')
    c.poly([(20, 104), (36, 102), (36, 106), (22, 110)], 'l')
    # The kimono showing between the coat's open fronts, then the hakama.
    c.poly([(38, 50), (54, 50), (58, 78), (60, 90), (34, 90), (36, 70)], 'R')
    c.poly([(33, 88), (61, 88), (68, 140), (55 + s, 141), (48, 114), (41, 141), (28 - s, 140)], 'H')
    for (x0, x1) in ((40, 36), (47, 46), (54, 57), (59, 64)):
        c.line((x0, 92), (x1, 138), 0.5, 'G', only='H')
    # The coat's near front panel, falling past the hip.
    c.poly([(52, 50), (57, 52), (60, 80), (62, 112), (56, 114), (56, 82)], 'C')
    # The obi, the hilt and guard crossing it.
    c.poly([(34, 78), (59, 78), (60, 90), (33, 90)], 'o', only='RH')
    c.line((34, 84), (60, 84), 0.7, 'c', only='o')
    c.ellipse(62, 83, 1.5, 3.4, 'u')
    c.line((63, 82), (78, 75), 1.6, 'j')
    c.ellipse(78.5, 74.8, 1.3, 1.3, 'u')
    # Collar, and the scarf wound at the neck.
    c.line((41, 52), (47, 66), 1.4, 'w')
    c.line((52, 52), (46, 66), 1.4, 'w')
    c.ellipse(46, 48, 9.5, 4.4, 'F')
    # Near arm in the coat's sleeve, lined red, the hand on the pole.
    c.poly([(50, 50), (58, 52), (67, 72), (63, 78), (54, 70)], 'C')
    c.poly([(54, 70), (67, 72), (66, 96), (57, 100), (51, 90)], 'C')
    c.poly([(56, 96), (66, 92), (66, 96), (57, 100)], 'l')
    c.ellipse(67, 75, 3.0, 2.8, 's')
    # The pole and the lantern hanging from its tip.
    c.line((65, 78), (88, 52), 1.0, 'n')
    sway = 1 if step else 0
    c.line((88, 52), (88 + sway, 64), 0.55, 'n')
    lx, ly = 88 + sway, 76
    c.ellipse(lx, ly, 7.0, 10.5, 'L')
    for k in range(-2, 3):
        c.line((lx - 7, ly + k * 4), (lx + 7, ly + k * 4), 0.45, 'x', only='L')
    c.poly([(lx - 5, ly - 12.5), (lx + 5, ly - 12.5), (lx + 5, ly - 9.5), (lx - 5, ly - 9.5)], 'x')
    c.poly([(lx - 5, ly + 9.5), (lx + 5, ly + 9.5), (lx + 5, ly + 12.5), (lx - 5, ly + 12.5)], 'x')
    c.ellipse(lx, ly + 1, 2.8, 4.2, 'y', only='Lx')
    # Feet: tabi on geta under the hakama's hem, one forward mid-step.
    for (fx, fy) in (((37, 140), (58, 140)) if not step else ((33, 139), (62, 141))):
        c.ellipse(fx, fy + 3, 4.6, 2.8, 't')
        c.poly([(fx - 5.5, fy + 6), (fx + 6.5, fy + 6), (fx + 6.5, fy + 8.5), (fx - 5.5, fy + 8.5)], 'g')
        c.line((fx - 1, fy + 3), (fx + 3, fy + 4), 0.6, 'z', only='t')
    # Neck and head: the face in the hat's shade, one glint in the eye.
    c.poly([(42, 38), (49, 38), (49, 50), (42, 50)], 'd')
    c.ellipse(46, 31, 10.5, 12, 's')
    c.poly([(30, 18), (62, 18), (62, 32), (30, 32)], 'd', only='s')
    c.ellipse(37, 28, 9, 9, 'h')
    c.poly([(44, 27), (49, 27), (45, 37), (42, 35)], 'h', only='sd')
    c.ellipse(52, 32, 1.6, 2.2, 'e', only='sd')
    c.ellipse(52.5, 31.3, 0.7, 0.7, 'y', only='e')
    c.line((54, 40), (56, 39.5), 0.5, 'm', only='s')
    # The sugegasa: wide and shallow, tilted down to the front, woven, with a red band.
    c.poly([(45, 2), (84, 24), (79, 27), (46, 27), (16, 22), (10, 19)], 'k')
    c.ellipse(47, 23, 36, 3.6, 'k', angle=0.08)
    for k in range(-6, 7):
        c.line((45, 3), (47 + k * 6, 24 + k * 0.4), 0.3, 'q', only='k')
    c.line((30, 14), (62, 16), 0.9, 'a', only='kq')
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
