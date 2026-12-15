import sys,struct; sys.path.insert(0,'tools')
from gbastate import St
from logo import to_img
from PIL import Image
s=St('/tmp/emu/mode.state')
CARDS=[(0x379610,0x373050),(0x37df28,None),(0x37b91c,None)]
def load(rom,k):
    hdr=[0x379610,0x37df28,0x37b91c][k]
    mstruct=[0x37320c,0x3735a4,0x3733d8][k]
    n=struct.unpack_from('<I',rom,hdr+4)[0]; data=struct.unpack_from('<I',rom,hdr+8)[0]-0x08000000
    mp=struct.unpack_from("<I",rom,mstruct+12)[0]-0x08000000
    return n,data,mp
def render(rom,k):
    n,data,mp=load(rom,k)
    px=[[0]*104 for _ in range(136)]
    for r in range(17):
        for c in range(13):
            e=struct.unpack_from('<H',rom,mp+(r*13+c)*2)[0]; t=e&0x3ff; hf=e&0x400; vf=e&0x800
            if t>=n: continue
            d=rom[data+t*64:data+t*64+64]
            for y in range(8):
                for x in range(8):
                    X=c*8+(7-x if hf else x); Y=r*8+(7-y if vf else y)
                    px[Y][X]=d[y*8+x]
    return px
if __name__=='__main__':
    rom=open(sys.argv[1],'rb').read()
    W=Image.new('RGB',(330,136))
    for k in range(3):
        print(load(rom,k))
        W.paste(to_img(render(rom,k),s.color),(k*110,0))
    W.resize((990,408),0).save('/tmp/cards.png')
