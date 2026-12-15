import sys,struct; sys.path.insert(0,'tools'); sys.path.insert(0,'tools/gfx')
from cards import load, render, s
from logo import *
from PIL import Image
rom=bytearray(open(sys.argv[1],'rb').read())
FREE=int(sys.argv[3],16)
TEXT={78,79,74,75}
WHITE,DARK=78,79
L=[(1,DARK)]
def wf(f): return WHITE
titles=[["Banker","Survival"],["Versus Mode"],["Gauntlet Mode"]]
previews=[]
for k in range(3):
    n,data,mp=load(rom,k)
    px=render(rom,k)
    orig=[r[:] for r in px]
    if k==0:
        for y in range(9,50):
            row=[px[y][x] for x in range(8,96)]
            bgc=[c for c in row if c in (88,89,90,91)]
            from collections import Counter
            cc=[c for c,_ in Counter(bgc).most_common(2)] or [89]
            if len(cc)==1: cc=cc*2
            # parity mapping from existing pixels
            par={}
            for x in range(8,96):
                if px[y][x] in cc: par[(x+y)&1]=px[y][x]
            for x in range(8,96):
                v=px[y][x]
                near=any(px[y+dy][x+dx] in (78,79) for dy in (-1,0,1) for dx in (-1,0,1))
                if v in TEXT or (v==93 and near):
                    px[y][x]=par.get((x+y)&1,cc[0])
        y=12
        for i,t in enumerate(titles[0]):
            m=styled(mask(t,'cblack',17,1),[(2,74),(1,DARK)],wf)
            x0=12 if i==0 else 96-len(m[0])-4
            blit(px,m,x0,y); y+=len(m)-2
    else:
        for y in range(8,30):
            for x in range(8,96):
                px[y][x]=DARK if 9<=y<=28 else px[y][x]
        for x in range(8,96): px[9][x]=74; px[28][x]=74
        sz=15
        while True:
            m=styled(mask(titles[k][0],'cblack',sz,0),[(1,DARK)],wf)
            if len(m[0])<=84: break
            sz-=1
        blit(px,m,8+(88-len(m[0]))//2,10+(18-len(m))//2)
    # retile changed tiles
    tiles=[bytes(rom[data+i*64:data+i*64+64]) for i in range(n)]
    newmap={}
    for r in range(17):
        for c in range(13):
            o=mp+(r*13+c)*2
            e=struct.unpack_from('<H',rom,o)[0]
            if any(px[r*8+y][c*8+x]!=orig[r*8+y][c*8+x] for y in range(8) for x in range(8)):
                t=bytes(px[r*8+y][c*8+x] for y in range(8) for x in range(8))
                if t in tiles: idx=tiles.index(t)
                else: tiles.append(t); idx=len(tiles)-1
                struct.pack_into('<H',rom,o,idx)
    hdr=[0x379610,0x37df28,0x37b91c][k]
    blob=b''.join(tiles)
    rom[FREE:FREE+len(blob)]=blob
    struct.pack_into('<I',rom,hdr+4,len(tiles)); struct.pack_into('<I',rom,hdr+8,0x08000000+FREE)
    print(k,'tiles',n,'->',len(tiles),hex(FREE))
    FREE=(FREE+len(blob)+3)&~3
    previews.append(render(rom,k))
open(sys.argv[2],'wb').write(rom)
print('free now',hex(FREE))
W=Image.new('RGB',(330,136))
for k,p in enumerate(previews): W.paste(to_img(p,s.color),(k*110,0))
W.resize((990,408),0).save('/tmp/cards.png')
