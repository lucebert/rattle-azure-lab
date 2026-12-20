import sys, zlib, struct
sys.path.insert(0, sys.argv[1])
from mio import mio
from pal import PAL
S = 8
frames = [mio(False), mio(True)]
W = 40 * 2 + 4; H = 64
img = [[(20, 18, 30)] * (W * S) for _ in range(H * S)]
for fi, c in enumerate(frames):
    for y in range(64):
        for x in range(40):
            k = c[y][x]
            if k != '.':
                col = PAL[k]
                for yy in range(S):
                    for xx in range(S):
                        img[y * S + yy][(fi * 44 + x) * S + xx] = col
raw = b''.join(b'\0' + bytes([v for p in row for v in p]) for row in img)
def chunk(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', W * S, H * S, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b'')
open(sys.argv[2], 'wb').write(png)
