"""Graphics helpers: tile <-> pixel conversion, game-font text drawing."""
import json

FONT = json.load(open('tools/gfx/font6.json'))

def glyph_cols(ch):
    g = FONT[ch]
    cols = [x for x in range(6) if any(r[x] == '#' for r in g)]
    if not cols:
        return g, 0, 3
    return g, cols[0], cols[-1] - cols[0] + 1

def text_width(s, sp=1):
    w = 0
    for ch in s:
        _, _, cw = glyph_cols(ch)
        w += cw + sp
    return w - sp if s else 0

def draw_text(px, x0, y0, s, color, shadow=None, sp=1, bg=None):
    """px: dict-like 2D list px[y][x]; draws only onto pixels whose value is in bg (if given)."""
    x = x0
    for ch in s:
        g, c0, cw = glyph_cols(ch)
        for gy, row in enumerate(g):
            for gx in range(cw):
                if row[c0 + gx] == '#':
                    X, Y = x + gx, y0 + gy
                    if shadow is not None:
                        for dx, dy in ((1, 0), (0, 1), (1, 1)):
                            if 0 <= Y + dy < len(px) and 0 <= X + dx < len(px[0]) and (bg is None or px[Y + dy][X + dx] in bg):
                                px[Y + dy][X + dx] = ('S', shadow)
                    px[Y][X] = ('T', color)
        x += cw + sp
    # resolve markers
    for row in px:
        for i, v in enumerate(row):
            if isinstance(v, tuple):
                row[i] = v[1]

def tiles8_to_px(data, wt, ht):
    px = [[0] * (wt * 8) for _ in range(ht * 8)]
    for t in range(wt * ht):
        tx, ty = t % wt, t // wt
        for i in range(64):
            px[ty * 8 + i // 8][tx * 8 + i % 8] = data[t * 64 + i]
    return px

def px_to_tiles8(px, wt, ht):
    out = bytearray(wt * ht * 64)
    for t in range(wt * ht):
        tx, ty = t % wt, t // wt
        for i in range(64):
            out[t * 64 + i] = px[ty * 8 + i // 8][tx * 8 + i % 8]
    return bytes(out)

def tiles4_to_px(data, wt, ht):
    px = [[0] * (wt * 8) for _ in range(ht * 8)]
    for t in range(wt * ht):
        tx, ty = t % wt, t // wt
        for i in range(32):
            b = data[t * 32 + i]
            y, x = i // 4, (i % 4) * 2
            px[ty * 8 + y][tx * 8 + x] = b & 15
            px[ty * 8 + y][tx * 8 + x + 1] = b >> 4
    return px

def px_to_tiles4(px, wt, ht):
    out = bytearray(wt * ht * 32)
    for t in range(wt * ht):
        tx, ty = t % wt, t // wt
        for i in range(32):
            y, x = i // 4, (i % 4) * 2
            out[t * 32 + i] = (px[ty * 8 + y][tx * 8 + x] & 15) | ((px[ty * 8 + y][tx * 8 + x + 1] & 15) << 4)
    return bytes(out)
