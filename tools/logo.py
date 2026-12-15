"""Render bold styled text as palette-index pixel arrays (no anti-aliasing)."""
from PIL import Image, ImageDraw, ImageFont

FONTS = {
    'black': '/usr/share/fonts/truetype/noto/NotoSans-Black.ttf',
    'cblack': '/usr/share/fonts/truetype/noto/NotoSans-CondensedBlack.ttf',
    'xcblack': '/usr/share/fonts/truetype/noto/NotoSans-ExtraCondensedBlack.ttf',
    'scblack': '/usr/share/fonts/truetype/noto/NotoSans-SemiCondensedBlack.ttf',
    'bold': '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
}

def mask(text, font='cblack', size=16, spacing=0):
    f = ImageFont.truetype(FONTS[font], size)
    # draw per char for custom spacing
    widths = [f.getbbox(c)[2] - f.getbbox(c)[0] if c != ' ' else size // 3 for c in text]
    W = sum(widths) + spacing * (len(text) - 1) + 4
    H = size * 2
    im = Image.new('1', (W, H), 0)
    d = ImageDraw.Draw(im); d.fontmode = '1'
    x = 2
    for c, w in zip(text, widths):
        if c != ' ':
            bb = f.getbbox(c)
            d.text((x - bb[0], 0), c, font=f, fill=1)
        x += w + spacing
    bb = im.getbbox()
    im = im.crop(bb)
    return [[im.getpixel((x, y)) for x in range(im.width)] for y in range(im.height)]

def dilate(m, r=1):
    H, W = len(m), len(m[0])
    out = [[0] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if m[y][x]:
                for dy in range(-r, r + 1):
                    for dx in range(-r, r + 1):
                        if 0 <= y + dy < H and 0 <= x + dx < W:
                            out[y + dy][x + dx] = 1
    return out

def pad(m, p):
    W = len(m[0]) + 2 * p
    return [[0] * W for _ in range(p)] + [[0] * p + r + [0] * p for r in m] + [[0] * W for _ in range(p)]

def styled(m, layers, grad=None):
    """layers: list of (radius, color) outer->inner outlines; grad: function(y_frac)->fill color.
    Returns index array (0 = transparent)."""
    P = max(r for r, _ in layers) if layers else 0
    m = pad(m, P)
    H, W = len(m), len(m[0])
    out = [[0] * W for _ in range(H)]
    for r, c in sorted(layers, key=lambda t: -t[0]):
        d = dilate(m, r) if r else m
        for y in range(H):
            for x in range(W):
                if d[y][x]:
                    out[y][x] = c
    ys = [y for y in range(H) if any(m[y])]
    y0, y1 = ys[0], ys[-1]
    for y in range(H):
        for x in range(W):
            if m[y][x]:
                out[y][x] = grad((y - y0) / max(1, y1 - y0)) if grad else 1
    return out

def blit(dst, src, x0, y0, transparent=0):
    for y, row in enumerate(src):
        for x, v in enumerate(row):
            if v != transparent and 0 <= y0 + y < len(dst) and 0 <= x0 + x < len(dst[0]):
                dst[y0 + y][x0 + x] = v

def to_img(px, color):
    H, W = len(px), len(px[0])
    im = Image.new('RGB', (W, H))
    P = im.load()
    for y in range(H):
        for x in range(W):
            P[x, y] = color(px[y][x])
    return im

def gmask(text, sp=1):
    """Mask from the game's own 6x11 dialogue font (proportional)."""
    import sys; sys.path.insert(0, 'tools')
    from gfx import glyph_cols
    cols = []
    for i, ch in enumerate(text):
        g, c0, cw = glyph_cols(ch)
        for x in range(cw):
            cols.append([1 if g[y][c0 + x] == '#' else 0 for y in range(11)])
        if i < len(text) - 1:
            for _ in range(sp):
                cols.append([0] * 11)
    m = [[cols[x][y] for x in range(len(cols))] for y in range(11)]
    while m and not any(m[0]): m.pop(0)
    while m and not any(m[-1]): m.pop()
    return m
