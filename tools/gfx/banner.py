import sys,collections; sys.path.insert(0,'tools')
from obj import *; from logo import *
from PIL import Image
rom=bytearray(open(sys.argv[1],'rb').read())
base=0x151c4c
CELLS={298:'yo',314:'ku',330:'sen',346:'yo',362:'ri',378:'ku',394:'sen',410:'a',426:'ri',442:'ku',458:'ex',474:'a',490:'ri',506:'ex',522:'a',538:'ex',554:'to',570:'bar',586:'ta',602:'su'}
# words: (text, [(key, cell_x)])
WORDS=[("HEAT",[('yo',86),('sen',122)]),
       ("START",[('su',64),('ta',95),('bar',125),('to',153)]),
       ("CLEAR!!",[('ku',-24),('ri',7),('a',35),('ex',67)])]
SZ=26
def word_img(text,xs,style):
    m=mask(text,'cblack',SZ,1)
    s=styled(m,style[0],style[1])
    x0=min(xs); x1=max(xs)+32
    canvas=[[0]*(x1-x0) for _ in range(32)]
    while len(s[0])>x1-x0:
        return None
    blit(canvas,s,(x1-x0-len(s[0]))//2,(32-len(s))//2)
    return canvas,x0
def style_for(c):
    if set(c)<={15}: return ([(2,15)],lambda f:15)
    fill=12 if c[12]>=c[13] else 13
    outer=1 if c[1]>=c[2] else 2
    return ([(2,outer),(1,15)],lambda f,fill=fill:fill)
keycell={}
for t,k in CELLS.items(): keycell.setdefault(k,[]).append(t)
for text,cells in WORDS:
    for key,cx in cells:
        for t in keycell[key]:
            o=base+t*32
            px=obj_px(rom,o,32,32)
            c=collections.Counter(v for r in px for v in r if v)
            r=word_img(text,[x for _,x in cells],style_for(c))
            assert r,(text)
            canvas,x0=r
            sub=[row[cx-x0:cx-x0+32] for row in canvas]
            rom[o:o+512]=px_obj(sub,32,32)
open(sys.argv[2],'wb').write(rom)
# --- tournament round banners: 1回戦 / 2回戦 -> ROUND 1 / ROUND 2 (shared 回 642 + 戦 626 cells)
import struct as _st
sys.path.insert(0,'tools')
from panel import rec_parts, squeeze
rom=bytearray(open(sys.argv[2],'rb').read())
c=collections.Counter(v for t in (626,642) for r in obj_px(rom,base+t*32,32,32) for v in r if v)
fill=12 if c[12]>=c[13] else 13; outer=1 if c[1]>=c[2] else 2
m=styled(squeeze(mask("ROUND",'xcblack',40,1),58,24),[(2,outer),(1,15)],lambda f:fill)
canvas=[[0]*64 for _ in range(32)]
blit(canvas,m,(64-len(m[0]))//2,(32-len(m))//2)
for t,x in ((642,0),(626,32)):
    o=base+t*32; rom[o:o+512]=px_obj([r[x:x+32] for r in canvas],32,32)
for rec in (0x158428,0x158460):
    n,p=_st.unpack_from('<II',rom,rec); p-=0x08000000
    parts=rec_parts(rom,rec)
    d0=min(X for X,Y,t,s in parts)
    for k,(X,Y,t,s) in enumerate(parts):
        nx={642:d0,626:d0+32}.get(t,d0+66)
        _st.pack_into('<I',rom,p+k*16,((Y&0xffff)<<16)|(nx&0xffff))
open(sys.argv[2],'wb').write(rom)
