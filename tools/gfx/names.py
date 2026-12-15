import sys; sys.path.insert(0,'tools')
from obj import *; from logo import to_img, styled, blit
from font5x7 import fmask, bmask
from PIL import Image
rom=bytearray(open(sys.argv[1],'rb').read())
NAMES=["Croket","Worcester","Risotto","Pudding","Fondvaux","Aburamy","Bavarois","Kushikatsu","Durian","Daifukoo",
"Rebanira","T-Bone","Black Gown","Host","Po","Anchovy","Konowata","Burg","Dog","Father","Kid","Menchi","???","Ban King"]
prev=[]
for k,name in enumerate(NAMES):
    b=0x570f5c+k*512
    r=obj_px(rom,b,32,16); l=obj_px(rom,b+256,32,16)
    px=[l[y]+r[y] for y in range(16)]
    for y in range(3,13):
        for x in range(3,61): px[y][x]=2 if 3<y<12 and 3<x<60 else 1
    m=None
    if True:
        mm=fmask(name,1)
        s=styled(mm,[(1,1)],lambda f:12) if len(mm[0])<=56 else styled(mm,[],lambda f:12)
        if len(s[0])>58: s=[r for r in styled(mm,[],lambda f:12)]
    blit(px,s,(64-len(s[0]))//2,(16-len(s))//2)
    rom[b:b+256]=px_obj([row[32:] for row in px],32,16)
    rom[b+256:b+512]=px_obj([row[:32] for row in px],32,16)
    prev.append(px)
open(sys.argv[2],'wb').write(rom)
p=objpal('/tmp/emu/name1.state',1)
W=Image.new('RGB',(4*68,6*18))
for i,px in enumerate(prev): W.paste(to_img(px,lambda v:p[v]),((i%4)*68,(i//4)*18))
W.resize((W.width*3,W.height*3),0).save('/tmp/names.png')
