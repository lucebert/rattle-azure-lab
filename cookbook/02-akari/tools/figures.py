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
    """Mio, three-quarter view facing right, about 5.5 heads tall: 96 x 152."""
    c = Canvas(96, 152)
    s = 1 if step else 0
    # Long hair down the back, behind everything.
    c.poly([(26, 22), (40, 14), (44, 40), (40, 70), (34, 96), (24, 100), (20, 80), (22, 50)], 'h')
    # Far sleeve: a long furisode sleeve hanging from the far shoulder.
    c.poly([(30, 52), (40, 50), (42, 76), (38, 118), (24, 122), (20, 112), (24, 80)], 'S')
    # The kimono: narrow at the shoulders, a gentle A-line to the hem.
    c.poly([(32, 50), (56, 50), (60, 78), (63, 112), (66, 140), (28 + s, 140), (28, 112), (30, 78)], 'R')
    # The obi, and its bow at the back.
    c.poly([(30, 76), (60, 76), (61, 90), (29, 90)], 'o', only='R')
    c.line((30, 80), (61, 80), 0.9, 'c', only='o')
    c.line((30, 86), (61, 86), 0.9, 'c', only='o')
    c.ellipse(24, 80, 7, 6, 'o', angle=-0.4)
    c.ellipse(22, 90, 5, 8, 'o', angle=0.3)
    c.ellipse(27, 84, 3, 3, 'c')
    # Collar: a white V, the near side over the far one.
    c.line((40, 50), (47, 66), 1.6, 'w')
    c.line((52, 50), (46, 66), 1.6, 'w')
    # Near arm, bent forward, its sleeve draping down from the forearm.
    c.poly([(50, 52), (58, 54), (66, 74), (62, 80), (54, 70)], 'S')
    c.poly([(54, 70), (66, 74), (64, 104), (56, 108), (50, 96)], 'S')
    c.ellipse(66, 76, 3.2, 3, 's')
    # The pole, from the hand forward and up, and the lantern hanging from its tip.
    c.line((64, 80), (88, 54), 1.1, 'n')
    sway = 1 if step else 0
    c.line((88, 54), (88 + sway, 66), 0.6, 'n')
    lx, ly = 88 + sway, 78
    c.ellipse(lx, ly, 7.5, 11, 'L')
    for k in range(-2, 3):
        c.line((lx - 7, ly + k * 4), (lx + 7, ly + k * 4), 0.5, 'x', only='L')
    c.poly([(lx - 5, ly - 13), (lx + 5, ly - 13), (lx + 5, ly - 10), (lx - 5, ly - 10)], 'x')
    c.poly([(lx - 5, ly + 10), (lx + 5, ly + 10), (lx + 5, ly + 13), (lx - 5, ly + 13)], 'x')
    c.ellipse(lx, ly + 1, 3, 4.5, 'y', only='Lx')
    # Sakura on the kimono and the sleeves.
    for (fx, fy) in ((36, 100), (52, 118), (42, 130), (58, 96), (30, 60), (34, 108), (60, 132),
                     (26, 104), (32, 92), (58, 90), (60, 100)):
        for a in range(5):
            ang = a * 2 * math.pi / 5 - math.pi / 2
            c.ellipse(fx + 2.2 * math.cos(ang), fy + 2.2 * math.sin(ang), 1.5, 1.5, 'p', only='RS')
    # Feet: white tabi on geta, one forward when mid-step.
    for (fx, fy) in (((36, 140), (50, 140)) if not step else ((33, 139), (55, 141))):
        c.ellipse(fx, fy + 3, 5, 3, 't')
        c.poly([(fx - 6, fy + 6), (fx + 7, fy + 6), (fx + 7, fy + 9), (fx - 6, fy + 9)], 'g')
        c.line((fx - 1, fy + 3), (fx + 3, fy + 4), 0.7, 'z', only='t')
    # Neck and head.
    c.poly([(42, 40), (49, 40), (49, 52), (42, 52)], 's')
    c.ellipse(45, 27, 13, 15, 's')
    # Hair over the head: the crown, bangs cut in strands, a lock before the ear.
    c.ellipse(40, 20, 13, 12, 'h')
    c.poly([(30, 20), (55, 13), (57, 23), (54, 21), (51, 25), (48, 20), (45, 24), (41, 20)], 'h')
    c.poly([(36, 24), (40, 24), (39, 46), (35, 44)], 'h')
    # A bun on top, with a kanzashi: a flower and dangling charms.
    c.ellipse(38, 10, 9, 7, 'h')
    for a in range(6):
        ang = a * math.pi / 3
        c.ellipse(29 + 3 * math.cos(ang), 10 + 3 * math.sin(ang), 2.2, 2.2, 'f')
    c.ellipse(29, 10, 1.6, 1.6, 'u')
    for k in range(3):
        c.line((27 + k * 2 - s, 13), (26 + k * 2 - s, 22 + k * 2), 0.5, 'u')
        c.ellipse(26 + k * 2 - s, 23 + k * 2, 1.2, 1.2, 'f')
    # The face: an eye with a highlight, a brow, a blush, a mouth.
    c.ellipse(52, 29, 2.2, 3.2, 'e', only='s')
    c.ellipse(52.6, 27.8, 0.9, 0.9, 'y', only='e')
    c.line((49, 24.5), (55, 25), 0.6, 'h', only='s')
    c.ellipse(53, 35, 2.5, 1.4, 'b', only='s')
    c.line((54, 38.5), (56, 38), 0.6, 'm', only='s')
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
