"""Find visible sprites in an mGBA state and locate their tile data in the ROM."""
import struct
SHAPES = {(0,0):(8,8),(0,1):(16,16),(0,2):(32,32),(0,3):(64,64),(1,0):(16,8),(1,1):(32,8),(1,2):(32,16),(1,3):(64,32),(2,0):(8,16),(2,1):(8,32),(2,2):(16,32),(2,3):(32,64)}

def sprites(statepath, rom):
    st = open(statepath, 'rb').read(); oam = st[0xC00:0x1000]; vram = st[0x1000:0x19000]
    out = []
    for i in range(128):
        a0, a1, a2 = struct.unpack_from('<3H', oam, i * 8)
        if (a0 >> 8) & 3 == 2: continue
        y = a0 & 255; x = a1 & 511; w, h = SHAPES[(a0 >> 14, a1 >> 14)]; t = a2 & 1023
        if y >= 160 and y < 256 - h: continue
        n = w * h // 64
        data = vram[0x10000 + t * 32:0x10000 + t * 32 + n * 32]
        off = None
        if any(data):
            off = rom.find(data)
            if off < 0:
                # locate via first non-empty tile
                for k in range(n):
                    tt = data[k * 32:k * 32 + 32]
                    if any(tt):
                        j = rom.find(tt)
                        if j >= 0: off = (j - k * 32, 'partial')
                        break
        out.append(dict(i=i, x=x if x < 256 else x - 512, y=y if y < 160 else y - 256, w=w, h=h, tile=t, pal=a2 >> 12, off=off, bpp8=(a0 >> 13) & 1, hf=(a1 >> 12) & 1, vf=(a1 >> 13) & 1))
    return out
