def o8_read(rom,o,w,h):
    px=[[0]*w for _ in range(h)]
    for ty in range(h//8):
        for tx in range(w//8):
            t=o+(ty*(w//8)+tx)*64
            for y in range(8):
                for x in range(8): px[ty*8+y][tx*8+x]=rom[t+y*8+x]
    return px
def o8_write(rom,o,w,h,px):
    for ty in range(h//8):
        for tx in range(w//8):
            t=o+(ty*(w//8)+tx)*64
            for y in range(8):
                for x in range(8): rom[t+y*8+x]=px[ty*8+y][tx*8+x]
LOGO=[(0x3b70c0,0,0,64,64),(0x3b60c0,64,0,64,64),(0x3b5ec0,0,64,32,16),(0x3b5cc0,32,64,32,16),
      (0x3b5ac0,64,64,32,16),(0x3b58c0,96,64,32,16),(0x3b57c0,128,0,8,32),(0x3b56c0,128,32,8,32),(0x3b5640,128,64,8,16)]
def logo_read(rom):
    px=[[0]*136 for _ in range(80)]
    for o,X,Y,w,h in LOGO:
        p=o8_read(rom,o,w,h)
        for y in range(h):
            for x in range(w): px[Y+y][X+x]=p[y][x]
    return px
def logo_write(rom,px):
    for o,X,Y,w,h in LOGO:
        o8_write(rom,o,w,h,[r[X:X+w] for r in px[Y:Y+h]])
