"""Save/quit menu (START on status screen): message lines + SAVE/QUIT/BACK sprites."""
import sys; sys.path.insert(0,'tools')
from panel import *
from obj import obj_px, px_obj
from logo import mask, styled, blit
from font5x7 import fmask
rom=bytearray(open(sys.argv[1],'rb').read())
# message lines: 26 x 21 tile image at 0x3cc228, 8px text bands, text colour 11 on 1
cells=seq(0x3cc228,26,21); px=grid_read(rom,cells)
LINES={16:"SAVE YOUR PROGRESS SO FAR.",40:"QUIT THE GAME FOR NOW.",64:"GO BACK TO THE GAME.",
       74:"SAVE NOW. IS THAT OK?",98:"SAVE COMPLETE!",108:"QUIT THE GAME?",
       122:"IF YOU QUIT WITHOUT SAVING, YOUR",132:"PROGRESS WILL BE LOST. OK?"}
for y0,t in LINES.items():
    for y in range(y0,y0+8):
        for x in range(208): px[y][x]=1
    m=fmask(t); w=len(m[0]); assert w<=206,t
    X=(208-w)//2
    for y in range(7):
        for x in range(w):
            if m[y][x]: px[y0+y][X+x]=11
grid_write(rom,cells,px)
# menu sprites
def big(t): return styled(mask(t,'cblack',20,1),[(3,12),(2,15),(1,4)],lambda f:1)
def put(parts,W,t):
    canvas=[[0]*W for _ in range(32)]
    m=big(t); assert len(m[0])<=W and len(m)<=26,(t,len(m[0]),len(m))
    blit(canvas,m,(W-len(m[0]))//2,0)
    x=0
    for off,w in parts:
        sub=[r[x:x+w] for r in canvas]; rom[off:off+w*32//2]=px_obj(sub,w,32); x+=w
put([(0x3d0948,64)],64,"SAVE")
put([(0x3cfe48,64),(0x3cfd48,16)],80,"QUIT")
put([(0x3d0248,64)],64,"BACK")
def small(t): return styled(mask(t,'cblack',15,1),[(3,11),(2,15),(1,4)],lambda f:1)
for parts,t in (([(0x3d0e48,32),(0x3d0d48,16)],"YES"),([(0x3d0748,32),(0x3d0648,16)],"NO")):
    canvas=[[0]*48 for _ in range(32)]
    m=small(t); assert len(m[0])<=48 and len(m)<=18,(t,len(m[0]),len(m))
    blit(canvas,m,(48-len(m[0]))//2,0)
    x=0
    for off,w in parts:
        sub=[r[x:x+w] for r in canvas]; rom[off:off+w*32//2]=px_obj(sub,w,32); x+=w
open(sys.argv[2],'wb').write(rom)
