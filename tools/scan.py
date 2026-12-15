"""Summarize a state: DISPCNT/BGCNT, BG tile ROM bases, sprites with ROM offsets."""
import sys,struct; sys.path.insert(0,'tools')
from gbastate import St
from sprites import sprites
from collections import Counter
from PIL import Image
st=sys.argv[1]; rom=open(sys.argv[2],'rb').read(); tag=sys.argv[3]
s=St(st); raw=open(st,'rb').read(); v=raw[0x1000:0x19000]
print('DISPCNT',hex(s.h(0)),[hex(s.h(8+2*n)) for n in range(4)])
im=Image.new('RGBA',(1024,256),(255,0,255,255))
for n in range(4):
    if s.h(0)&(0x100<<n): im.paste(s.bg(n).crop((0,0,256,256)),(n*256,0))
im.save('/tmp/%s_bgs.png'%tag)
for n in range(4):
    if not s.h(0)&(0x100<<n): continue
    cnt=s.h(8+2*n); cb=((cnt>>2)&3)*0x4000; sb=((cnt>>8)&31)*0x800; b8=cnt&0x80
    ts=32*(2 if b8 else 1)
    used=set(struct.unpack_from('<H',v,sb+i*2)[0]&0x3ff for i in range(1024))
    c=Counter()
    for t in used:
        d=v[cb+t*ts:cb+t*ts+ts]
        if len(set(d))<3: continue
        i=rom.find(d); c[hex(i-t*ts) if i>=0 else None]+=1
    print('BG',n,'cb',hex(cb),'sb',hex(sb//0x800),'8bpp' if b8 else '4bpp',c.most_common(6))
for x in sprites(st,rom):
    print(' spr',x['i'],x['x'],x['y'],x['w'],x['h'],'pal',x['pal'],'8bpp' if x['bpp8'] else '',x['off'] if not isinstance(x['off'],int) else hex(x['off']))
