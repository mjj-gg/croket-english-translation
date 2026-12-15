import sys; sys.path.insert(0,'tools')
from gfx import *
from PIL import Image
sys.path.insert(0,'tools'); from gbastate import St
rom=bytearray(open(sys.argv[1],'rb').read())
base=0x375bd0; SZ=77*64
blank=bytes(rom[base-SZ:base])
texts=[
 ["Enter Banker","Survival and","fight to be","the champ!"],
 ["Free battles","with friends","or the CPU!"],
 ["Beat Bankers","one by one.","How far can","you go?"],
]
st=St('/tmp/emu/mode.state')
prev=[]
for k,lines in enumerate(texts):
    px=tiles8_to_px(blank,11,7)
    n=len(lines); lh=12; top=(56-n*lh)//2+1
    for i,l in enumerate(lines):
        w=text_width(l); assert w<=76,(l,w)
        draw_text(px,(88-w)//2,top+i*lh,l,22,shadow=27,bg={25})
    rom[base+k*SZ:base+(k+1)*SZ]=px_to_tiles8(px,11,7)
    im=Image.new('RGB',(88,56)); P=im.load()
    for y in range(56):
        for x in range(88): P[x,y]=st.color(px[y][x])
    prev.append(im)
W=Image.new('RGB',(90*3,56))
for i,im in enumerate(prev): W.paste(im,(i*90,0))
W.resize((W.width*4,224),Image.NEAREST).save('/tmp/descnew.png')
open(sys.argv[2],'wb').write(rom)
