"""Link-cable check screen: CHECKING LINK / PLEASE WAIT!!"""
import sys; sys.path.insert(0,'tools')
from panel import strip_write, place
from logo import mask, styled
rom=bytearray(open(sys.argv[1],'rb').read())
T=[(0x3a4730,64),(0x3a4330,64),(0x3a3f30,64),(0x3a3d30,32)]
g=lambda f:1 if f<0.45 else (2 if f<0.7 else 3)
m=styled(mask("CHECKING LINK",'cblack',26,1),[(4,10),(3,8),(2,7),(1,4)],g)
strip_write(rom,T,32,place(224,32,m,y=1))
S=[(0x3a5970,32),(0x3a5870,32),(0x3a5770,32),(0x3a5670,32),(0x3a5630,8)]
m=[[11 if v else 0 for v in r] for r in mask("PLEASE WAIT!!",'cblack',19,1)]
strip_write(rom,S,16,place(136,16,m))
open(sys.argv[2],'wb').write(rom)
