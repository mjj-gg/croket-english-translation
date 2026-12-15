"""Status (SELECT) screen: stage titles, quota strips, GOAL label, BANK, stats, START bar."""
import sys; sys.path.insert(0,'tools')
from panel import *
from logo import mask, styled, blit, gmask
from font5x7 import fmask, bmask
rom=bytearray(open(sys.argv[1],'rb').read())

def center(px,m,x0,x1,y0,y1,color=None):
    w=len(m[0]); h=len(m)
    assert w<=x1-x0 and h<=y1-y0,(w,h,x1-x0,y1-y0)
    X=x0+(x1-x0-w)//2; Y=y0+(y1-y0-h)//2
    for y in range(h):
        for x in range(w):
            v=m[y][x]
            if v: px[Y+y][X+x]=color if color is not None else v
def join(ms,gap):
    H=max(len(m) for m in ms); out=[[] for _ in range(H)]
    for i,m in enumerate(ms):
        off=H-len(m)
        for y in range(H):
            out[y]+= (m[y-off] if y>=off else [0]*len(m[0])) + ([0]*gap if i<len(ms)-1 else [])
    return out
def fill(px,x0,x1,y0,y1,c,only=None):
    for y in range(y0,y1):
        for x in range(x0,x1):
            if only is None or px[y][x] in only: px[y][x]=c

# 1. stage titles 7x3 tiles: HEATS / ROUND 1 / ROUND 2 / FINAL
for k,t in enumerate(["HEATS","ROUND 1","ROUND 2","FINAL"]):
    cells=seq(0x4064cc+k*672,7,3); px=grid_read(rom,cells)
    fill(px,0,56,4,21,2)
    m=join([mask(w,'xcblack',17 if k in (0,3) else 15,0) for w in t.split()],3)
    center(px,m,0,56,4,21,1)
    grid_write(rom,cells,px)

# 2. quota strips 15x2 tiles (number sprite sits at x~71-96 on strip 0)
for k,t in enumerate(["Kinka left:","Get 2000 Kinka!","Collect curry items!","Win the tournament!"]):
    cells=seq(0x406fcc+k*960,15,2); px=grid_read(rom,cells)
    fill(px,0,117,0,13,2)
    m=gmask(t)
    if k==0: blit(px,[[1 if v else 0 for v in r] for r in m],3,1)
    else: center(px,m,0,117,1,12,1)
    grid_write(rom,cells,px)

# 3. BANK label on the 5 bank icons (6x3 tiles)
for k in range(5):
    cells=seq(0x407ecc+k*576,6,3); px=grid_read(rom,cells)
    fill(px,20,48,10,23,15,only=(12,13,14))
    m=styled(bmask("BANK"),[(1,13)],lambda f:14)
    blit(px,m,48-len(m[0])-1,11)
    grid_write(rom,cells,px)

# 4. block-A panels located via the status-screen tilemap
TB=[(306,423,0x3f22a4)]
MAP=[[None]*30 for _ in range(20)]
import struct
SCR=open('tools/gfx/info_map.bin','rb').read()
def cells_at(x0,y0,w,h):
    out=[]
    for ty in range(y0,y0+h):
        row=[]
        for tx in range(x0,x0+w):
            e=struct.unpack_from('<H',SCR,(ty*32+tx)*2)[0]; t=e&0x3ff
            row.append((0x3f22a4+t*32,bool(e&0x400),bool(e&0x800)) if 306<=t<=423 else None)
        out.append(row)
    return out
# GOAL (was ノルマ)
cells=cells_at(0,3,5,2); px=grid_read(rom,cells)
fill(px,7,33,3,9,2)
center(px,fmask("GOAL"),5,35,2,9,1)
grid_write(rom,cells,px)
# stats labels
cells=cells_at(16,15,14,5); px=grid_read(rom,cells)
for i,t in enumerate(["POWER","SPEED","TECH"]):
    y0=[10,20,30][i]
    fill(px,15,48,y0,y0+10,3,only=(1,8,9))
    center(px,fmask(t),15,48,y0,y0+9,1)
grid_write(rom,cells,px)
# START -> SAVE/QUIT bar
cells=cells_at(0,18,17,2); px=grid_read(rom,cells)
fill(px,0,59,3,16,0); fill(px,72,136,3,16,0)
for t,x0,x1 in (("START",0,59),("SAVE/EXIT",72,136)):
    m=styled(mask(t,"cblack",12,0),[(2,10),(1,1)],lambda f:7 if f<0.3 else 3)
    center(px,m,x0,x1,3,16)
grid_write(rom,cells,px)
open(sys.argv[2],'wb').write(rom)
# 5. Croket name on the BG0 portrait banner (was コロッケ)
rom=bytearray(open(sys.argv[2],'rb').read())
SC0=open('tools/gfx/info_map0.bin','rb').read()
cells=[]
for ty in range(10,14):
    row=[]
    for tx in range(10):
        e=struct.unpack_from('<H',SC0,(ty*32+tx)*2)[0]; t=e&0x3ff
        row.append((0x3f76a0+t*32,bool(e&0x400),bool(e&0x800)) if t<129 else None)
    cells.append(row)
px=grid_read(rom,cells)
tmpl=[[v or 5 for v in px[2]],[v or 5 for v in px[3]]]
for y in range(8,27):
    for x in range(73): px[y][x]=tmpl[y%2][x]
m=styled(mask("CROKET",'xcblack',19,1),[(1,13)],lambda f:1)
blit(px,m,3,8+(19-len(m))//2)
grid_write(rom,cells,px)
open(sys.argv[2],'wb').write(rom)
