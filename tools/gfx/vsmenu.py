"""Versus / Gauntlet setup screens: header, names, messages, stats, stage, time, CPU level, rules."""
import sys; sys.path.insert(0,'tools')
from panel import *
from logo import mask, styled, blit, gmask
from font5x7 import fmask, bmask
rom=bytearray(open(sys.argv[1],'rb').read())
ST='tools/gfx/'
S147=lambda m:styled(m,[(2,7),(1,4)],lambda f:1)
def sprtext(segs,H,text,y=None,maxh=None):
    W=sum(w for _,w in segs)
    m=S147(fit(text,W,maxh or H,2))
    strip_write(rom,segs,H,place(W,H,m,y=y))
# header
sprtext([(0x38ff28,64),(0x38fb28,64),(0x38fa28,16)],32,"CHARACTER SELECT",y=2,maxh=20)
# option titles
sprtext([(0x38f6e8,32),(0x38f5e8,32),(0x38f4e8,32)],16,"STAGE")
sprtext([(0x38f928,32),(0x38f828,32),(0x38f7e8,8)],16,"TIME")
sprtext([(0x38aa28,32),(0x38a928,32),(0x38ab28,8)],16,"CPU LEVEL")
sprtext([(0x390468,32),(0x390368,32),(0x390328,8)],16,"TIME/LEVEL")
# rule choice 48x32 two lines
for segs,(a,b) in (([(0x38a428,32),(0x38a328,16)],("LIFE","MATCH")),([(0x38a728,32),(0x38a628,16)],("KINKA","MATCH"))):
    W=48; c=[[0]*W for _ in range(32)]
    for i,t in enumerate((a,b)):
        m=S147(fit(t,W,16,2)); blit(c,m,(W-len(m[0]))//2,i*16+(16-len(m))//2)
    strip_write(rom,segs,32,c)
# CPU level buttons 32x16: text f on 9 inside frame
for off,t in ((0x38ba28,"EASY"),(0x38bb28,"MED"),(0x38bc28,"HARD")):
    px=strip_read(rom,[(off,32)],16)
    for y in range(3,11):
        for x in range(3,27): px[y][x]=9
    m=fmask(t); X=3+(24-len(m[0]))//2
    for y in range(7):
        for x in range(len(m[0])):
            if m[y][x]: px[3+y][X+x]=15
    strip_write(rom,[(off,32)],16,px)
# stage names: (parts as (off,width)) text f on 2
STAGES=[([(0x38be28,32)],"Ship"),([(0x38bf28,32)],"Plains"),([(0x38c1a8,32),(0x38c0a8,32)],"Jungle"),
        ([(0x38c2a8,32)],"Rocks"),([(0x38c4e8,32),(0x38c468,16)],"Ruins"),([(0x38c5e8,32)],"River"),
        ([(0x38c7e8,32),(0x38c6e8,32)],"Desert"),([(0x38ca68,32),(0x38c968,32)],"Lava"),
        ([(0x38cd68,32),(0x38cc68,32),(0x38cb68,32)],"Cave"),([(0x38cf68,32),(0x38ce68,32)],"Old Mine"),
        ([(0x38d168,32),(0x38d068,32)],"Arena")]
from gfx import text_width
for segs,t in STAGES:
    W=sum(w for _,w in segs)
    s='['+t+']' if text_width('['+t+']')<=W else t
    m=gmask(s); assert len(m[0])<=W,(t,len(m[0]),W)
    c=[[2]*W for _ in range(16)]
    blit(c,[[15 if v else 0 for v in r] for r in m],(W-len(m[0]))//2,1)
    strip_write(rom,segs,16,c)
# character name plates 64x16: right half at base, left at base+256; fill 12 outline 9
NAMES=["Croket","Worcester","Risotto","Pudding","Fondvaux","Aburamy","Bavarois","Kushikatsu",
       "Durian","Daifukoo","Rebanira","T-Bone","Black Gown","Po"]
for k,t in enumerate(NAMES):
    b=0x38d6e8+k*512
    m=styled(fit(t.upper(),64,12,1),[(1,9)],lambda f:12)
    strip_write(rom,[(b+256,32),(b,32)],16,place(64,16,m,y=0))
from font5x7 import tmask
m=styled(tmask("BANKER"),[(1,4)],lambda f:7)
strip_write(rom,[(0x38d2e8,32)],16,place(32,16,m,y=0))
# BG message blocks 8x4 tiles (two 16px lines): fill 4, outline 1, outer f
for k,(a,b) in enumerate((("PICK A","BANKER!"),("PLEASE","WAIT!"),("STREAK",None))):
    cells=seq(0x382744+(230+32*k)*32,8,4); px=[[0]*64 for _ in range(32)]
    for i,t in enumerate((a,b)):
        if not t: continue
        m=styled(fit(t,64,16,2),[(2,15),(1,1)],lambda f:4)
        blit(px,m,(64-len(m[0]))//2,i*16+(16-len(m))//2)
    if k==2:
        from font5x7 import tmask
        m=styled(tmask("WINS"),[(2,15),(1,1)],lambda f:4); blit(px,m,64-len(m[0]),16+(16-len(m))//2+1)
    grid_write(rom,cells,px)
# stats labels on BG3 (cols 11-16, rows 4-8 of the char-select map)
import struct
MAP=open(ST+'vs_map3.bin','rb').read()
cells=[]
for ty in range(4,10):
    row=[]
    for tx in range(11,17):
        e=struct.unpack_from('<H',MAP,(ty*32+tx)*2)[0]; t=e&0x3ff
        row.append((0x382738+t*32,bool(e&0x400),bool(e&0x800)))
    cells.append(row)
px=grid_read(rom,cells)
for i,t in enumerate(["POWER","SPEED","TECH"]):
    y0=[9,20,33][i]
    for y in range(y0,y0+8):
        for x in range(11,43):
            if px[y][x] in (3,6,13): px[y][x]=1
    m=fmask(t); X=11+(32-len(m[0]))//2
    for y in range(7):
        for x in range(len(m[0])):
            if m[y][x]: px[y0+y][X+x]=3
grid_write(rom,cells,px)
open(sys.argv[2],'wb').write(rom)
