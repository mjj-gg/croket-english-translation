import sys; sys.path.insert(0,'tools')
from obj import *; from font5x7 import tmask
rom=bytearray(open(sys.argv[1],'rb').read())
def edit(off,w,h,fn):
    px=obj_px(rom,off,w,h); fn(px); rom[off:off+w*h//2]=px_obj(px,w,h)
# LIFE: life sprite part at 0x14bcac (32x16), text region x16..34 y2..7 ; bg 1, text 9
def life(px):
    for y in range(2,8):
        for x in range(16,32):
            if px[y][x]==9 and y<8: px[y][x]=1
    m=tmask('LIFE')
    for y,r in enumerate(m):
        for x,v in enumerate(r):
            if v: px[2+y][17+x]=9
edit(0x14bcac,32,16,life)
def label(text):
    def f(px):
        for y in range(7,14):
            for x in range(1,23): px[y][x]=1
        m=tmask(text)
        x0=1+(22-len(m[0]))//2
        for y,r in enumerate(m):
            for x,v in enumerate(r):
                if v: px[8+y][x0+x]=15
    return f
edit(0x14c06c,32,16,label('WALK'))
edit(0x14c36c,32,16,label('DASH'))
open(sys.argv[2],'wb').write(rom)
