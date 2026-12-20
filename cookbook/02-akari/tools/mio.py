"""Generates Mio, 40x64, as rows of palette letters, for game.rt."""
import sys
W, H = 40, 64

def blank(): return [['.'] * W for _ in range(H)]

def put(c, x, y, k):
    if 0 <= x < W and 0 <= y < H: c[y][x] = k

def ellipse(c, cx, cy, rx, ry, k, only=None):
    for y in range(H):
        for x in range(W):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                if only is None or c[y][x] in only: c[y][x] = k

def rect(c, x0, y0, x1, y1, k, only=None):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if 0 <= x < W and 0 <= y < H and (only is None or c[y][x] in only): c[y][x] = k

def trap(c, y0, y1, l0, r0, l1, r1, k):
    for y in range(y0, y1 + 1):
        t = (y - y0) / max(1, y1 - y0)
        rect(c, round(l0 + (l1 - l0) * t), y, round(r0 + (r1 - r0) * t), y, k)

def mio(step):
    c = blank()
    sway = 1 if step else 0
    # back hair, falling behind the shoulders
    for y in range(12, 36):
        w = 9 if y < 30 else 9 - (y - 30)
        rect(c, 4 - (sway if y > 26 else 0), y, 4 + w, y, 'h')
    # sleeves first (behind the body): long furisode sleeve of the far arm
    trap(c, 31, 51, 6, 12, 4, 12, 'R')
    rect(c, 4, 50, 12, 51, 'r')
    # torso
    trap(c, 28, 56, 12, 27, 9, 30, 'R')
    # near arm, bent forward, holding the lantern
    trap(c, 31, 43, 25, 30, 26, 34, 'R')
    rect(c, 31, 43, 34, 44, 'r')
    rect(c, 33, 40, 35, 42, 's'); put(c, 33, 42, 'S')
    # head
    ellipse(c, 17, 14, 14, 13, 'h')
    ellipse(c, 19.5, 19, 10, 8.5, 's')
    # bangs, in strands
    for x in range(8, 31):
        end = 12 + (2 if (x // 3) % 2 else 0) + (1 if x in (16, 17, 25) else 0)
        for y in range(4, end + 1):
            if c[y][x] in 'sh': c[y][x] = 'h'
    # side lock in front of the ear, toward the viewer
    rect(c, 28, 12, 29, 24, 'h'); put(c, 28, 25, 'h')
    # hair shading: dark at the back, a light band, a shine
    for y in range(H):
        for x in range(W):
            if c[y][x] == 'h' and (x < 8 or (x < 11 and y > 18)): c[y][x] = 'k'
    for x in range(10, 26):
        y = 6 + abs(x - 18) // 4
        if c[y][x] == 'h': c[y][x] = 'H'
        if c[y + 1][x] == 'h' and x % 3: c[y + 1][x] = 'H'
    for x, y in ((14, 6), (15, 6), (21, 6), (22, 7), (16, 7)): put(c, x, y, 'j')
    for x in range(9, 31, 3):
        put(c, x, 13, 'k')
    # eyes: far one at 14..17, near one at 22..26; tall, with two highlights
    for (x0, x1) in ((14, 17), (22, 26)):
        rect(c, x0 - 1, 15, x1, 15, 'e')          # upper lashes
        put(c, x1 + 1, 15, 'e'); put(c, x1 + 1, 14, 'e')
        rect(c, x0, 16, x1, 22, 'i')               # iris
        rect(c, x0, 16, x1, 16, 'e')
        rect(c, x0 + 1, 17, x1 - 1, 19, 'e')       # pupil
        rect(c, x0, 17, x0 + 1, 18, 'y')           # big highlight
        put(c, x1 - 1, 21, 'y')                    # small highlight
        rect(c, x0 + 1, 21, x1 - 2, 22, 'I')       # lower glow
        rect(c, x0, 23, x1, 23, 'S')               # lower lid
    # brows, blush, nose, mouth
    rect(c, 14, 13, 16, 13, 'k'); rect(c, 22, 13, 25, 13, 'k')
    rect(c, 12, 24, 14, 24, 'b'); rect(c, 24, 24, 26, 24, 'b')
    put(c, 21, 22, 'S')
    rect(c, 20, 25, 22, 25, 'm'); put(c, 21, 26, 'S')
    # face shade under the bangs and at the jaw
    for x in range(10, 30):
        if c[14][x] == 's': c[14][x] = 'S'
    for y in range(22, 28):
        for x in range(9, 14):
            if c[y][x] == 's': c[y][x] = 'S'
    # neck
    rect(c, 18, 27, 21, 28, 'S')
    # kanzashi: a flower in the hair, and a dangling charm
    for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1), (-1, -1), (1, 1), (1, -1), (-1, 1)):
        put(c, 7 + dx * 2, 7 + dy * 2, 'f'); put(c, 7 + dx, 7 + dy, 'f')
    put(c, 7, 7, 'F')
    for y in range(10, 16): put(c, 4 - sway, y, 'u')
    put(c, 4 - sway, 16, 'f'); put(c, 3 - sway, 16, 'f')
    # collar: a white V
    for i in range(7):
        put(c, 15 + i // 2, 28 + i, 'w'); put(c, 14 + i // 2, 28 + i, 'W')
        put(c, 24 - i // 2, 28 + i, 'w'); put(c, 25 - i // 2, 28 + i, 'w')
    # obi, with a cord and a bow at the back
    rect(c, 10, 39, 29, 43, 'o', only='R')
    rect(c, 10, 39, 29, 39, 'O', only='o'); rect(c, 10, 43, 29, 43, 'O', only='o')
    rect(c, 10, 41, 29, 41, 'u', only='o')
    put(c, 20, 41, 'f')
    trap(c, 36, 40, 7, 9, 4, 10, 'o'); trap(c, 41, 45, 4, 10, 7, 9, 'o')
    rect(c, 7, 39, 9, 42, 'O')
    put(c, 4, 39, 'O'); put(c, 4, 43, 'O')
    # kimono shading: light from the lantern on the right, shadow on the left, folds
    for y in range(28, 57):
        for x in range(W):
            if c[y][x] == 'R':
                right_edge = c[y][x + 1] not in 'Rrqp' if x + 1 < W else True
                if right_edge or (x >= 27 and y > 44): c[y][x] = 'q'
                elif x <= 11 or x in (15, 22) and y > 44: c[y][x] = 'r'
    rect(c, 9, 55, 30, 56, 'r')
    # sakura on the kimono
    for (fx, fy) in ((14, 47), (25, 50), (19, 53), (8, 34), (27, 34), (11, 52), (8, 45)):
        if c[fy][fx] in 'Rrq':
            for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): put(c, fx + dx, fy + dy, 'p')
            put(c, fx, fy, 'F')
    # feet: white tabi, geta with red straps
    if step:
        feet = ((15, 58), (23, 57))
    else:
        feet = ((13, 57), (22, 57))
    for fx, fy in feet:
        rect(c, fx, fy, fx + 3, fy + 2, 't')
        put(c, fx + 1, fy + 1, 'z'); put(c, fx + 2, fy + 1, 'z')
        rect(c, fx - 1, fy + 3, fx + 4, fy + 4, 'G')
        put(c, fx, fy + 5, 'g'); put(c, fx + 3, fy + 5, 'g')
    # the lantern, hanging from the hand
    ly = 46 + (1 if step else 0)
    lx = 35
    for y in range(42, ly): put(c, lx, y, 'n')
    rect(c, lx - 3, ly, lx + 3, ly + 1, 'c')
    ellipse(c, lx, ly + 7, 4.6, 5.4, 'L')
    for y in range(ly + 3, ly + 12, 2):
        for x in range(lx - 5, lx + 6):
            if 0 <= y < H and 0 <= x < W and c[y][x] == 'L': c[y][x] = 'l'
    ellipse(c, lx, ly + 7, 2, 2.4, 'x', only='Ll')
    rect(c, lx - 2, ly + 13, lx + 2, ly + 13, 'c')
    put(c, lx, ly + 14, 'n')
    return c

def emit(name, c):
    rows = [''.join(r) for r in c]
    # trim empty rows at top
    while rows and set(rows[0]) == {'.'}: rows.pop(0)
    out = [f'const {name}: [&[u8]; {len(rows)}] = [']
    out += [f'    b"{r}",' for r in rows]
    out.append('];')
    return '\n'.join(out), len(rows)

if __name__ == '__main__':
    a, na = emit('MIO_A', mio(False))
    b, nb = emit('MIO_B', mio(True))
    print(a); print(); print(b)
