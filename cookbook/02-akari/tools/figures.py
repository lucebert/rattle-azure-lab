"""Generates the high-resolution figures for the canvas display, as material masks.

Each figure is drawn from smooth shapes into a grid of material letters ('.' is empty).
The page shades them (edges, moonlight, the lantern) and sets them in glyphs, so a mask
holds only what each point is made of. Run it to print the Rattle constants for art.rt:

    python3 tools/figures.py > /tmp/art.txt
"""
import math

class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.c = [['.'] * w for _ in range(h)]

    def fill(self, inside, k, only=None):
        for y in range(self.h):
            for x in range(self.w):
                if inside(x + 0.5, y + 0.5) and (only is None or self.c[y][x] in only):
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
    """Mio as a wandering samurai, three-quarter view facing right: 96 x 152.

    A wide straw sugegasa shades her face; a scarf and a long ponytail stream behind her; a
    katana rides at her hip; red kimono over indigo hakama; the lantern on its pole.
    """
    c = Canvas(96, 152)
    s = 1 if step else 0
    # Behind everything: the ponytail and the scarf's tail, both flying back.
    c.poly([(36, 26), (42, 30), (34, 48), (22, 64), (12, 70), (16, 58), (26, 42)], 'h')
    c.poly([(40, 46), (44, 52), (30, 60), (14, 70), (4, 74), (10, 64), (24, 54)], 'F')
    # The katana's scabbard, slung through the obi, its end sweeping back.
    c.line((60, 84), (12, 104), 2.2, 'K')
    c.line((14, 103), (10, 105), 2.4, 'u')
    # Far sleeve.
    c.poly([(30, 52), (40, 50), (42, 76), (38, 112), (24, 116), (20, 106), (24, 80)], 'S')
    # Kimono top, then the hakama: wide pleated trousers, flaring to the ground.
    c.poly([(32, 50), (56, 50), (60, 78), (61, 90), (29, 90), (30, 78)], 'R')
    c.poly([(29, 88), (61, 88), (68, 140), (54 + s, 141), (47, 112), (40, 141), (24 - s, 140)], 'H')
    for (x0, x1) in ((36, 31), (44, 42), (52, 56), (58, 64)):
        c.line((x0, 92), (x1, 138), 0.55, 'G', only='H')
    # The obi, with the katana's hilt and guard crossing it.
    c.poly([(29, 78), (61, 78), (62, 90), (28, 90)], 'o', only='RH')
    c.line((29, 82), (62, 82), 0.8, 'c', only='o')
    c.line((29, 87), (62, 87), 0.8, 'c', only='o')
    c.ellipse(60, 84, 1.6, 3.4, 'u')
    c.line((61, 83), (74, 77), 1.7, 'j')
    c.ellipse(74.5, 76.8, 1.4, 1.4, 'u')
    # Collar, and the scarf wound at the neck.
    c.line((40, 52), (47, 68), 1.5, 'w')
    c.line((52, 52), (46, 68), 1.5, 'w')
    c.ellipse(46, 48, 9, 4.2, 'F')
    # Near arm, its sleeve draping from the forearm, the hand on the pole.
    c.poly([(50, 52), (58, 54), (66, 72), (62, 78), (54, 70)], 'S')
    c.poly([(54, 70), (66, 72), (64, 98), (56, 102), (50, 92)], 'S')
    c.ellipse(66, 75, 3.2, 3, 's')
    # Sakura on the kimono and the sleeves only.
    for (fx, fy) in ((30, 60), (36, 70), (58, 62), (26, 98), (32, 88), (58, 92), (60, 84), (34, 106), (54, 76)):
        for a in range(5):
            ang = a * 2 * math.pi / 5 - math.pi / 2
            c.ellipse(fx + 2.0 * math.cos(ang), fy + 2.0 * math.sin(ang), 1.4, 1.4, 'p', only='RS')
    # The pole and the lantern hanging from its tip.
    c.line((64, 78), (88, 52), 1.1, 'n')
    sway = 1 if step else 0
    c.line((88, 52), (88 + sway, 64), 0.6, 'n')
    lx, ly = 88 + sway, 76
    c.ellipse(lx, ly, 7.5, 11, 'L')
    for k in range(-2, 3):
        c.line((lx - 7, ly + k * 4), (lx + 7, ly + k * 4), 0.5, 'x', only='L')
    c.poly([(lx - 5, ly - 13), (lx + 5, ly - 13), (lx + 5, ly - 10), (lx - 5, ly - 10)], 'x')
    c.poly([(lx - 5, ly + 10), (lx + 5, ly + 10), (lx + 5, ly + 13), (lx - 5, ly + 13)], 'x')
    c.ellipse(lx, ly + 1, 3, 4.5, 'y', only='Lx')
    # Feet: tabi on geta, one forward mid-step, under the hakama's hem.
    for (fx, fy) in (((32, 140), (56, 140)) if not step else ((28, 139), (60, 141))):
        c.ellipse(fx, fy + 3, 5, 3, 't')
        c.poly([(fx - 6, fy + 6), (fx + 7, fy + 6), (fx + 7, fy + 9), (fx - 6, fy + 9)], 'g')
        c.line((fx - 1, fy + 3), (fx + 3, fy + 4), 0.7, 'z', only='t')
    # Neck and head: the face in the hat's shade, a glint in the eye.
    c.poly([(42, 38), (49, 38), (49, 50), (42, 50)], 'd')
    c.ellipse(46, 30, 11, 12.5, 's')
    c.poly([(30, 18), (60, 18), (60, 31), (30, 31)], 'd', only='s')
    c.ellipse(37, 27, 9, 9, 'h')
    c.poly([(44, 26), (49, 26), (45, 36), (42, 34)], 'h', only='sd')
    c.ellipse(52, 31, 1.8, 2.6, 'e', only='sd')
    c.ellipse(52.6, 30.2, 0.8, 0.8, 'y', only='e')
    c.ellipse(53, 36.5, 2.2, 1.2, 'b', only='s')
    c.line((54, 39.5), (56, 39), 0.6, 'm', only='s')
    # The sugegasa: a wide, shallow cone of woven straw with a red band.
    c.poly([(47, 3), (79, 21), (74, 24), (47, 26), (20, 24), (15, 21)], 'k')
    c.ellipse(47, 22, 32, 3.8, 'k')
    for k in range(-5, 6):
        c.line((47, 4), (47 + k * 6, 23), 0.35, 'q', only='k')
    c.line((32, 14.5), (62, 14.5), 1.0, 'a', only='kq')
    return c.rows()


def kon(step):
    """Kon, the white fox spirit, facing right, its tail a blue flame: 84 x 60."""
    c = Canvas(84, 60)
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
