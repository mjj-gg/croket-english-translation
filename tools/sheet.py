"""Parse Konami sprite records: {count, ptr->parts}; part = (x, tile, size<<16|shape, ?) stride 16."""
import struct
from obj import obj_px
SH={(0,0):(8,8),(0,1):(16,16),(0,2):(32,32),(0,3):(64,64),(1,0):(16,8),(1,1):(32,8),(1,2):(32,16),(1,3):(64,32),(2,0):(8,16),(2,1):(8,32),(2,2):(16,32),(2,3):(32,64)}
def records(rom, lo, hi):
    out=[]
    for o in range(lo, hi, 4):
        n=struct.unpack_from('<I',rom,o)[0]; p=struct.unpack_from('<I',rom,o+4)[0]
        if 1<=n<=12 and 0x08000000+lo-0x400<=p<0x08000000+o and (0x08000000+o)-p==n*16:
            parts=[]
            for k in range(n):
                x,t,a,y=struct.unpack_from('<4I',rom,p-0x08000000+k*16)
                shape=a&0xffff; size=a>>16
                if (shape,size) not in SH: break
                parts.append((x,y,t,SH[(shape,size)]))
            else:
                out.append((o,parts))
    return out
def compose(rom, base, parts):
    W=max(x+w for x,y,t,(w,h) in parts); H=max(y+h for x,y,t,(w,h) in parts)
    px=[[0]*W for _ in range(H)]
    for x,y,t,(w,h) in parts:
        sub=obj_px(rom, base+t*32, w, h)
        for yy in range(h):
            for xx in range(w):
                if sub[yy][xx]: px[y+yy][x+xx]=sub[yy][xx]
    return px

def write_back(rom, base, parts, px):
    from obj import px_obj
    for x,y,t,(w,h) in parts:
        sub=[row[x:x+w] for row in px[y:y+h]]
        rom[base+t*32:base+t*32+w*h//2]=px_obj(sub,w,h)

def redraw(rom, base, parts, lines, fill, outline, font='cblack', size=16, align='center', game_font=False, shadow=None, maxsize=None):
    import sys; sys.path.insert(0,'tools')
    from logo import mask, gmask, styled, blit
    W=max(x+w for x,y,t,(w,h) in parts); H=max(y+h for x,y,t,(w,h) in parts)
    px=[[0]*W for _ in range(H)]
    n=len(lines)
    sz=size
    while True:
        ms=[styled(gmask(l) if game_font else mask(l,font,sz,0),[(1,outline)]+([(2,shadow)] if shadow else []),lambda f:fill) for l in lines]
        th=sum(len(m) for m in ms); tw=max(len(m[0]) for m in ms)
        if (tw<=W and th<=H) or game_font: break
        sz-=1
    y=(H-th)//2
    for m in ms:
        x=(W-len(m[0]))//2 if align=='center' else 0
        blit(px,m,x,y); y+=len(m)
    write_back(rom, base, parts, px)
    return px, sz
