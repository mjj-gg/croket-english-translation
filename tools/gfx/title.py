import sys; sys.path.insert(0,'tools')
from obj import *; from logo import *
from PIL import Image
rom=bytearray(open(sys.argv[1],'rb').read())
W=160
sz=14
while True:
    m=styled(mask('PRESS START BUTTON!','cblack',sz,1),[(2,2),(1,3)],lambda f:1)
    if len(m)<=15 and len(m[0])<=W: break
    sz-=1
print(sz,len(m[0]),len(m))
px=[[0]*W for _ in range(16)]
blit(px,m,(W-len(m[0]))//2,0)
for k,xo in zip((4,3,2,1,0),(0,32,64,96,128)):
    sub=[r[xo:xo+32] for r in px]
    rom[0x5d16e4+k*256:0x5d16e4+k*256+256]=px_obj(sub,32,16)
open(sys.argv[2],'wb').write(rom)
p=objpal('/tmp/emu/title.state',6)
to_img(px,lambda v:p[v] if v else (250,230,0)).resize((640,64),0).save('/tmp/ps.png')
