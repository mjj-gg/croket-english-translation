import sys; sys.path.insert(0,'tools')
from logo import *; from obj import *
from PIL import Image
rom=bytearray(open(sys.argv[1],'rb').read())
p3=objpal('/tmp/emu/mode.state',3); p2=objpal('/tmp/emu/mode.state',2)
# label: list of (rom offset, w, h) left->right
LABELS=[("Banker Survival",[(0x387608,32,16),(0x387508,32,16),(0x3874c8,8,16)]),
        ("Versus Mode",[(0x387f08,32,16),(0x387e08,32,16)]),
        ("Gauntlet Mode",[(0x387a88,32,16),(0x387988,32,16)])]
def grad(f): return 8
prev=[]
for text,parts in LABELS:
    W=sum(w for _,w,_ in parts)
    sp=1
    m=styled(gmask(text,sp),[(1,9)],grad)
    if len(m[0])>W:
        m=styled(gmask(text,0),[(1,9)],grad)
    print(text,len(m[0]),len(m))
    px=[[0]*W for _ in range(16)]
    blit(px,m,(W-len(m[0]))//2,(16-len(m))//2)
    x=0
    for o,w,h in parts:
        sub=[r[x:x+w] for r in px]
        rom[o:o+w*h//2]=px_obj(sub,w,h); x+=w
    prev.append(px)
open(sys.argv[2],'wb').write(rom)
I=Image.new('RGB',(80,60),(250,220,0))
for i,px in enumerate(prev):
    I.paste(to_img(px,lambda v:p2[v] if v else (250,220,0)),(0,i*20))
I.resize((480,360),0).save('/tmp/lab.png')
