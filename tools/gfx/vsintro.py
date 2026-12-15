"""Battle intro sprites (sheet 0x40bbcc): fighter names, ROUND 1-12 banners, CHALLENGER!!"""
import sys; sys.path.insert(0,'tools')
from panel import *
from logo import styled, mask
rom=bytearray(open(sys.argv[1],'rb').read())
B=0x40bbcc
def draw(o,text,layers,fill,pad):
    parts=rec_parts(rom,o); old=rec_read(rom,B,parts)
    W=len(old[0]); H=len(old)
    m=styled(fit(text,W,H,pad),layers,lambda f:fill)
    rec_write(rom,B,parts,place(W,H,m))
NAMES=["Croket","Worcester","Risotto","Pudding","Fondvaux","Aburamy","Bavarois","Kushikatsu",
       "Durian","Daifukoo","Rebanira","T-Bone","Black Gown","Po"]
for k,t in enumerate(NAMES):
    draw(0x411190+[0,0x68,0xd0,0x158,0x1e0,0x268,0x2d0,0x338,0x3a0,0x408,0x470,0x4f8,0x580,0x5e8][k],
         t.upper(),[(3,1),(2,15),(1,1)],4,3)
import struct
ROUNDS=[0x410e78,0x410eb0,0x410ee8,0x410f20,0x410f58,0x410f90,0x410fc8,0x411000,0x411038,0x411080,0x4110b8,0x411100]
# shared 64x32 block (tile 0) held 回戦 -> ROUND; move it left of the digit parts
m=styled(squeeze(mask("ROUND","xcblack",30,1),58,22),[(3,12),(2,9),(1,15)],lambda f:12)
rec_write(rom,B,[(0,0,0,(64,32))],place(64,32,m,y=32-len(m)))
for o in ROUNDS:
    n,ptr=struct.unpack_from('<II',rom,o); ptr-=0x08000000
    parts=rec_parts(rom,o)
    digs=[(k,p) for k,p in enumerate(parts) if p[2]!=0]
    d0=min(p[0] for k,p in digs)
    for k,(X,Y,t,(w,h)) in enumerate(parts):
        nx=d0 if t==0 else X+64
        struct.pack_into('<I',rom,ptr+k*16,((Y&0xffff)<<16)|(nx&0xffff))
parts=rec_parts(rom,0x411128)
m=styled(squeeze(mask("INTRUDER!!","xcblack",30,1),74,22),[(3,12),(2,9),(1,15)],lambda f:12)
rec_write(rom,B,parts,place(80,32,m))
open(sys.argv[2],'wb').write(rom)
