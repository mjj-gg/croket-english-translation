import struct
def obj_px(rom,o,w,h):
    tw,th=w//8,h//8
    px=[[0]*w for _ in range(h)]
    for t in range(tw*th):
        tx,ty=t%tw,t//tw
        d=rom[o+t*32:o+t*32+32]
        for i in range(64):
            px[ty*8+i//8][tx*8+i%8]=(d[i//2]>>(4*(i&1)))&15
    return px
def px_obj(px,w,h):
    tw,th=w//8,h//8; out=bytearray(tw*th*32)
    for t in range(tw*th):
        tx,ty=t%tw,t//tw
        for i in range(64):
            v=px[ty*8+i//8][tx*8+i%8]&15
            out[t*32+i//2]|=v<<(4*(i&1))
    return bytes(out)
def objpal(statepath,p):
    st=open(statepath,'rb').read(); pal=st[0x800:0xC00]
    return [(lambda c:((c&31)<<3,((c>>5)&31)<<3,((c>>10)&31)<<3))(struct.unpack_from('<H',pal,0x200+p*32+i*2)[0]) for i in range(16)]
