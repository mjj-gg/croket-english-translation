"""Pixel-level editing of 4bpp tile panels stored in ROM."""
import struct
from PIL import Image
def t4(rom,o):
    return [[(rom[o+y*4+x//2]>>(4*(x&1)))&15 for x in range(8)] for y in range(8)]
def p4(px):
    b=bytearray(32)
    for y in range(8):
        for x in range(8): b[y*4+x//2]|=(px[y][x]&15)<<(4*(x&1))
    return bytes(b)
def grid_read(rom,cells):
    """cells: 2D list of (addr,hflip,vflip) or None -> pixel 2D list"""
    H=len(cells)*8; W=len(cells[0])*8
    px=[[0]*W for _ in range(H)]
    for ty,row in enumerate(cells):
        for tx,c in enumerate(row):
            if c is None: continue
            a,hf,vf=c; t=t4(rom,a)
            for y in range(8):
                for x in range(8):
                    px[ty*8+(7-y if vf else y)][tx*8+(7-x if hf else x)]=t[y][x]
    return px
def grid_write(rom,cells,px,check=True):
    done={}
    for ty,row in enumerate(cells):
        for tx,c in enumerate(row):
            if c is None: continue
            a,hf,vf=c
            t=[[px[ty*8+(7-y if vf else y)][tx*8+(7-x if hf else x)] for x in range(8)] for y in range(8)]
            b=p4(t)
            if a in done and done[a]!=b and check:
                raise ValueError('shared tile conflict at %x (cell %d,%d)'%(a,tx,ty))
            done[a]=b; rom[a:a+32]=b
def seq(base,w,h):
    return [[(base+(y*w+x)*32,0,0) for x in range(w)] for y in range(h)]
def show(px,palrgb,path,z=4):
    H=len(px); W=len(px[0]); im=Image.new('RGB',(W,H))
    for y in range(H):
        for x in range(W): im.putpixel((x,y),palrgb[px[y][x]] if px[y][x] else (60,60,60))
    im.resize((W*z,H*z),0).save(path)
def statepal(state,bank):
    s=open(state,'rb').read()
    out=[]
    for i in range(16):
        c=struct.unpack_from('<H',s,0x800+(bank*16+i)*2)[0]
        out.append(((c&31)<<3,((c>>5)&31)<<3,((c>>10)&31)<<3))
    return out
def state_cells(state,sbn,x0,y0,w,h,tilebase_map):
    """tilebase_map: list of (lo,hi,romaddr_of_tile0) for VRAM tile ranges"""
    s=open(state,'rb').read(); v=s[0x1000:0x19000]; sb=sbn*0x800
    cells=[]
    for ty in range(y0,y0+h):
        row=[]
        for tx in range(x0,x0+w):
            e=struct.unpack_from('<H',v,sb+(ty*32+tx)*2)[0]; t=e&0x3ff
            a=None
            for lo,hi,b in tilebase_map:
                if lo<=t<=hi: a=b+t*32
            row.append((a,bool(e&0x400),bool(e&0x800)) if a else None)
        cells.append(row)
    return cells
def dump_idx(px):
    return '\n'.join(''.join('%x'%c if c else '.' for c in r) for r in px)
def strip_read(rom,segs,h):
    from obj import obj_px
    rows=[[] for _ in range(h)]
    for o,w in segs:
        p=obj_px(rom,o,w,h)
        for y in range(h): rows[y]+=p[y]
    return rows
def strip_write(rom,segs,h,px):
    from obj import px_obj
    x=0
    for o,w in segs:
        sub=[r[x:x+w] for r in px]; rom[o:o+w*h//2]=px_obj(sub,w,h); x+=w
def place(W,H,m,y=None,x=None):
    c=[[0]*W for _ in range(H)]
    assert len(m[0])<=W and len(m)<=H,(len(m[0]),len(m),W,H)
    X=(W-len(m[0]))//2 if x is None else x; Y=(H-len(m))//2 if y is None else y
    for yy,r in enumerate(m):
        for xx,v in enumerate(r):
            if v: c[Y+yy][X+xx]=v
    return c
def auto_cells(state,rom,bg,x0,y0,w,h,bases):
    """cells for BG `bg` region, mapping each tile to ROM via candidate bases (tile0 addr)."""
    s=open(state,'rb').read(); v=s[0x1000:0x19000]; io=s[0x400:0x800]
    cnt=struct.unpack_from('<H',io,8+2*bg)[0]; cb=((cnt>>2)&3)*0x4000; sb=((cnt>>8)&31)*0x800
    cells=[]
    for ty in range(y0,y0+h):
        row=[]
        for tx in range(x0,x0+w):
            e=struct.unpack_from('<H',v,sb+(ty*32+tx)*2)[0]; t=e&0x3ff
            d=v[cb+t*32:cb+t*32+32]; a=None
            for b in bases:
                if rom[b+t*32:b+t*32+32]==d: a=b+t*32; break
            row.append((a,bool(e&0x400),bool(e&0x800)) if a is not None and len(set(d))>1 else None)
        cells.append(row)
    return cells
def state_pal(state,bank,obj=False):
    s=open(state,'rb').read(); out=[]
    for i in range(16):
        c=struct.unpack_from('<H',s,0x800+(0x200 if obj else 0)+(bank*16+i)*2)[0]
        out.append(((c&31)<<3,((c>>5)&31)<<3,((c>>10)&31)<<3))
    return out
def fit(text,W,H,pad=0,fonts=('cblack','xcblack'),sizes=range(28,7,-1),sp=1):
    """largest TTF mask that fits in W x H after adding `pad` px on each side."""
    from logo import mask
    for s in sizes:
        for f in fonts:
            m=mask(text,f,s,sp)
            if len(m[0])+2*pad<=W and len(m)+2*pad<=H: return m
    raise ValueError('cannot fit '+text)
def rec_parts(rom,o):
    n,p=struct.unpack_from('<II',rom,o); p-=0x08000000
    SH={(0,0):(8,8),(0,1):(16,16),(0,2):(32,32),(0,3):(64,64),(1,0):(16,8),(1,1):(32,8),(1,2):(32,16),(1,3):(64,32),(2,0):(8,16),(2,1):(8,32),(2,2):(16,32),(2,3):(32,64)}
    out=[]
    for k in range(n):
        xy,t,a,_=struct.unpack_from('<4I',rom,p+k*16)
        X=xy&0xffff; X=X-65536 if X>32767 else X; Y=(xy>>16)&0xffff; Y=Y-65536 if Y>32767 else Y
        out.append((X,Y,t,SH[(a&0xffff,a>>16)]))
    return out
def rec_read(rom,B,parts):
    from obj import obj_px
    x0=min(p[0] for p in parts); y0=min(p[1] for p in parts)
    W=max(p[0]+p[3][0] for p in parts)-x0; H=max(p[1]+p[3][1] for p in parts)-y0
    px=[[0]*W for _ in range(H)]
    for X,Y,t,(w,h) in parts:
        sub=obj_px(rom,B+t*32,w,h)
        for yy in range(h):
            for xx in range(w):
                if sub[yy][xx]: px[Y-y0+yy][X-x0+xx]=sub[yy][xx]
    return px
def rec_write(rom,B,parts,px):
    from obj import px_obj
    x0=min(p[0] for p in parts); y0=min(p[1] for p in parts)
    for X,Y,t,(w,h) in parts:
        sub=[r[X-x0:X-x0+w] for r in px[Y-y0:Y-y0+h]]
        rom[B+t*32:B+t*32+w*h//2]=px_obj(sub,w,h)
def squeeze(m,W,H):
    """resize a 0/1 mask to W x H (nearest)."""
    from PIL import Image
    im=Image.new('1',(len(m[0]),len(m)))
    for y,r in enumerate(m):
        for x,v in enumerate(r):
            if v: im.putpixel((x,y),1)
    im=im.convert('L').resize((W,H),Image.BILINEAR)
    return [[1 if im.getpixel((x,y))>110 else 0 for x in range(W)] for y in range(H)]
