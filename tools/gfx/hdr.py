import sys,pickle,struct; sys.path.insert(0,'tools')
from logo import *
from gfx import tiles4_to_px, px_to_tiles4
from gbastate import St
from PIL import Image
s=St('/tmp/emu/mode.state')
rom=bytearray(open(sys.argv[1],'rb').read())
FR=[0x381158,0x381478,0x381798]
frames=[tiles4_to_px(bytes(rom[o:o+800]),5,5) for o in FR]
S=[[0]*120 for _ in range(64)]
g=lambda f: 1 if f<0.55 else (2 if f<0.8 else 3)
L=[(3,4),(2,15),(1,4)]
m1=styled(mask('MODE','cblack',25,1),L,g)
m2=styled(mask('SELECT','cblack',30,0),L,g)
print(len(m1[0]),len(m1),len(m2[0]),len(m2))
blit(S,m1,max(0,(82-len(m1[0]))//2),4)
blit(S,m2,(120-len(m2[0]))//2,64-len(m2))
PX,PY=78,0
comps=[]
for f in frames:
    C=[r[:] for r in S]
    for y in range(4,32):
        for x in range(10,40):
            if f[y][x] and C[PY+y][PX+x]==0: C[PY+y][PX+x]=f[y][x]
    for x in range(10,40):
        if f[31][x]:
            C[PY+32][PX+x]=15; C[PY+33][PX+x]=4
    for y in range(4,34):
        if C[PY+y][PX+39] not in (0,):
            C[PY+y][PX+40]=15; C[PY+y][PX+41]=4
    comps.append(C)
# tiles
def tile(C,tx,ty): return tuple(C[ty*8+y][tx*8+x] for y in range(8) for x in range(8))
pigpos={(10+c,r):90+r*5+c for r in range(5) for c in range(5)}
slots={}; mapv=[]
for ty in range(8):
    for tx in range(15):
        if (tx,ty) in pigpos: mapv.append(pigpos[(tx,ty)]); continue
        t=tile(comps[0],tx,ty)
        if t not in slots: slots[t]=len(slots)
        mapv.append(slots[t])
print('unique tiles',len(slots)); assert len(slots)<=90
base=0x380618
for t,i in slots.items():
    px=[list(t[y*8:y*8+8]) for y in range(8)]
    rom[base+i*32:base+i*32+32]=px_to_tiles4(px,1,1)
for k,o in enumerate(FR):
    sub=[row[80:120] for row in comps[k][0:40]]
    rom[o:o+800]=px_to_tiles4(sub,5,5)
for i,v in enumerate(mapv): struct.pack_into('<H',rom,0x374284+i*2,v)
open(sys.argv[2],'wb').write(rom)
def col(v): return (60,60,200) if v==0 else s.color(v)
W=Image.new('RGB',(370,64))
for k,C in enumerate(comps): W.paste(to_img(C,col),(k*125,0))
W.resize((1480,256),0).save('/tmp/hdrnew.png')
