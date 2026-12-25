import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import pickle,bisect,re,struct
class D:
    def __init__(s,v,rom):
        s.addr,s.ins,s.starts,s.calls=pickle.load(open(f'{JJP_TK}/sv5/dis/%s.pkl'%v,'rb'))
        s.d=open(rom,'rb').read()
        import numpy as np
        a=np.frombuffer(s.d[:len(s.d)//4*4],dtype=np.uint32)
        fp=a[((a&1)==1)&((a>>24)==8)&((a&0xFFFFFF)<0x320000)]
        st=set(s.calls)|set(int(x)-1 for x in fp)
        s.fs=sorted(st)
    def func(s,a):
        i=bisect.bisect_right(s.fs,a)-1; return s.fs[i]
    def ncallers(s,f): return len(s.calls.get(f,[]))
    def idx(s,a): return bisect.bisect_left(s.addr,a)
    def lit(s,i):
        m=re.search(r'ldr\s+(r\d+), \[pc, #0x([0-9a-f]+)\]',s.ins[i])
        if not m: return None
        t=((s.addr[i]+4)&~3)+int(m.group(2),16)-0x8000000
        return struct.unpack_from('<I',s.d,t)[0] if t+4<=len(s.d) else None
    def dis(s,a,n=40):
        i=s.idx(a); return '\n'.join('%x: %s'%(s.addr[j],s.ins[j]) for j in range(i,min(i+n,len(s.addr))))
V4=lambda: D('v104',f'{JJP_ROOT}/roms/journey_v104.gba')
V5=lambda: D('v105',f'{JJP_ROOT}/roms/journey_v105.gba')
