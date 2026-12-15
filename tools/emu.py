"""Minimal headless libretro frontend for mGBA (ctypes)."""
import ctypes as C, sys, os
from PIL import Image

CORE = '/usr/lib/x86_64-linux-gnu/libretro/mgba_libretro.so'
BTN = {'B':0,'Y':1,'SELECT':2,'START':3,'UP':4,'DOWN':5,'LEFT':6,'RIGHT':7,'A':8,'X':9,'L':10,'R':11}

class GameInfo(C.Structure):
    _fields_=[('path',C.c_char_p),('data',C.c_void_p),('size',C.c_size_t),('meta',C.c_char_p)]

ENV_CB=C.CFUNCTYPE(C.c_bool,C.c_uint,C.c_void_p)
VID_CB=C.CFUNCTYPE(None,C.c_void_p,C.c_uint,C.c_uint,C.c_size_t)
AUD_CB=C.CFUNCTYPE(None,C.c_int16,C.c_int16)
AUDB_CB=C.CFUNCTYPE(C.c_size_t,C.c_void_p,C.c_size_t)
POLL_CB=C.CFUNCTYPE(None)
STATE_CB=C.CFUNCTYPE(C.c_int16,C.c_uint,C.c_uint,C.c_uint,C.c_uint)

class Emu:
    def __init__(self, rom):
        self.lib=C.CDLL(CORE)
        self.pressed=set()
        self.fmt=0  # 0=0RGB1555,1=XRGB8888,2=RGB565
        self.frame=None
        def env(cmd,data):
            if cmd==10:  # SET_PIXEL_FORMAT
                self.fmt=C.cast(data,C.POINTER(C.c_int))[0]; return True
            if cmd in (9,31):  # system/save dir
                C.cast(data,C.POINTER(C.c_char_p))[0]=self._dir; return True
            if cmd==3: C.cast(data,C.POINTER(C.c_bool))[0]=False; return True
            return False
        self._dir=C.c_char_p(b'/tmp/emu'); os.makedirs('/tmp/emu',exist_ok=True)
        def vid(data,w,h,pitch):
            if data: self.frame=(C.string_at(data,pitch*h),w,h,pitch)
        def st(port,dev,idx,id_):
            return 1 if port==0 and dev==1 and id_ in self.pressed else 0
        self._cbs=[ENV_CB(env),VID_CB(vid),AUD_CB(lambda l,r:None),AUDB_CB(lambda d,n:n),POLL_CB(lambda:None),STATE_CB(st)]
        L=self.lib
        L.retro_set_environment(self._cbs[0]); L.retro_set_video_refresh(self._cbs[1])
        L.retro_set_audio_sample(self._cbs[2]); L.retro_set_audio_sample_batch(self._cbs[3])
        L.retro_set_input_poll(self._cbs[4]); L.retro_set_input_state(self._cbs[5])
        L.retro_init()
        self.romdata=open(rom,'rb').read()
        buf=C.create_string_buffer(self.romdata,len(self.romdata))
        self._buf=buf
        gi=GameInfo(rom.encode(),C.cast(buf,C.c_void_p),len(self.romdata),None)
        L.retro_load_game.restype=C.c_bool
        assert L.retro_load_game(C.byref(gi))
        L.retro_serialize_size.restype=C.c_size_t
        L.retro_serialize.restype=C.c_bool; L.retro_unserialize.restype=C.c_bool
    def run(self,n=1,buttons=()):
        self.pressed={BTN[b] for b in buttons}
        for _ in range(n): self.lib.retro_run()
        self.pressed=set()
    def tap(self,b,hold=4,after=20):
        self.run(hold,[b]); self.run(after)
    def shot(self,path=None):
        data,w,h,p=self.frame
        if self.fmt==1:
            im=Image.frombuffer('RGBX',(w,h),data,'raw','BGRX',p,1).convert('RGB')
        else:
            im=Image.frombuffer('RGB',(w,h),data,'raw','BGR;16' if self.fmt==2 else 'BGR;15',p,1)
        if path: im.save(path)
        return im
    def save(self,path):
        n=self.lib.retro_serialize_size(); b=C.create_string_buffer(n)
        assert self.lib.retro_serialize(b,n); open(path,'wb').write(b.raw)
    def load(self,path):
        d=open(path,'rb').read(); b=C.create_string_buffer(d,len(d))
        assert self.lib.retro_unserialize(b,len(d))
