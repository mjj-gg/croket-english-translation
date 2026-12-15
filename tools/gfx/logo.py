"""Title logo (8bpp sprites): CROKET! + DREAM BANKER SURVIVAL!"""
import sys; sys.path.insert(0,'tools')
from obj8 import logo_read, logo_write
from logo import mask, styled, blit
from panel import squeeze
rom=bytearray(open(sys.argv[1],'rb').read())
px=logo_read(rom)
for y in range(5,43):
    for x in range(136): px[y][x]=0
for y in range(48,80):
    for x in range(136): px[y][x]=0
def word(px,letters,x0,y0,H,font,size,gap=-2,maxw=None):
    ms=[]
    for ch,fill,shade in letters:
        m=mask(ch,font,size,0)
        ms.append((m,fill,shade))
    tw=sum(len(m[0]) for m,_,_ in ms)+gap*(len(ms)-1)
    sx=1.0
    if maxw and tw>maxw: sx=maxw/tw
    x=x0
    out=[]
    for m,fill,shade in ms:
        w=max(1,int(round(len(m[0])*sx)))
        m=squeeze(m,w,H)
        s=styled(m,[(3,15),(2,1)],lambda f,fill=fill,shade=shade:shade if f>0.72 else fill)
        out.append((s,x)); x+=w+int(gap*sx)
    return out,x
# CROKET!  rows 5..42 (38 rows): glyph height 32 + outline 3 each side
L=[('C',4,2),('R',7,5),('O',25,27),('K',10,8),('E',18,17),('T',13,12),('!',4,2)]
out,end=word(px,L,3,5,32,'xcblack',44,gap=1,maxw=130)
off=(136-(end-3+6))//2
for s,x in out: blit(px,s,x-3+off,5)
# subtitle rows 48..79: two lines, whole-word masks
from panel import fit
def sty(m,fill,shade): return styled(m,[(2,15),(1,1)],lambda f:shade if f>0.75 else fill)
a=sty(fit("DREAM",60,16,2,sp=1),23,28); b=sty(fit("BANKER",72,16,2,sp=1),18,17)
w=len(a[0])+len(b[0])+2; x=(136-w)//2
blit(px,a,x,48+(16-len(a))//2); blit(px,b,x+len(a[0])+2,48+(16-len(b))//2)
c=sty(fit("SURVIVAL!",136,17,2,sp=1),25,27)
blit(px,c,(136-len(c[0]))//2,63+(17-len(c))//2)
logo_write(rom,px)
open(sys.argv[2],'wb').write(rom)
