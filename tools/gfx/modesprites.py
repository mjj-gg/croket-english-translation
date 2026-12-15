import sys; sys.path.insert(0,'tools')
from sheet import *; from obj import objpal; from logo import to_img
from PIL import Image
rom=bytearray(open(sys.argv[1],'rb').read())
R=records(rom,0x388a00,0x388c00)
B=0x3874c8
jobs={1:["New Game"],3:["Continue"],5:["VS CPU"],6:["Link Battle"]}
prev=[]
p=objpal('/tmp/emu/sub_bs.state',4)
for i,lines in jobs.items():
    px,sz=redraw(rom,B,R[i][1],lines,1,4,size=17)
    print(lines,sz); prev.append(px)
open(sys.argv[2],'wb').write(rom)
W=Image.new('RGB',(90,4*36),(250,240,190))
for i,px in enumerate(prev): W.paste(to_img(px,lambda v:p[v] if v else (250,240,190)),(0,i*36))
W.resize((270,4*108),0).save('/tmp/recs.png')
