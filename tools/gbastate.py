"""Parse mGBA savestate: render BG layers / OBJ to images for analysis."""
import struct
from PIL import Image

class St:
    def __init__(self, path):
        s = open(path, 'rb').read()
        self.io = s[0x400:0x800]; self.pal = s[0x800:0xC00]; self.oam = s[0xC00:0x1000]
        self.vram = s[0x1000:0x19000]
    def h(self, o): return struct.unpack_from('<H', self.io, o)[0]
    def color(self, i):
        c = struct.unpack_from('<H', self.pal, i * 2)[0]
        return ((c & 31) << 3, ((c >> 5) & 31) << 3, ((c >> 10) & 31) << 3)
    def tile4(self, base, t):
        o = base + t * 32; d = self.vram[o:o + 32]
        return [[(d[y * 4 + x // 2] >> (4 * (x & 1))) & 15 for x in range(8)] for y in range(8)]
    def tile8(self, base, t):
        o = base + t * 64; d = self.vram[o:o + 64]
        return [[d[y * 8 + x] for x in range(8)] for y in range(8)]
    def bg(self, n, w=32, h=32):
        cnt = self.h(8 + 2 * n)
        cb = ((cnt >> 2) & 3) * 0x4000; sb = ((cnt >> 8) & 31) * 0x800; bpp8 = cnt & 0x80
        size = cnt >> 14
        W = 64 if size in (1, 3) else 32; H = 64 if size in (2, 3) else 32
        im = Image.new('RGBA', (W * 8, H * 8), (0, 0, 0, 0)); px = im.load()
        for ty in range(H):
            for tx in range(W):
                blk = (tx // 32) + (ty // 32) * (2 if W == 64 else 1)
                e = struct.unpack_from('<H', self.vram, sb + blk * 0x800 + ((ty % 32) * 32 + tx % 32) * 2)[0]
                t = e & 0x3ff; hf = e & 0x400; vf = e & 0x800; p = e >> 12
                tl = self.tile8(cb, t) if bpp8 else self.tile4(cb, t)
                for y in range(8):
                    for x in range(8):
                        c = tl[y][x]
                        if c:
                            ci = c if bpp8 else p * 16 + c
                            X = tx * 8 + (7 - x if hf else x); Y = ty * 8 + (7 - y if vf else y)
                            px[X, Y] = self.color(ci) + (255,)
        return im
