import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import struct,sys
sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from charmap import dec
E_=open('roms/journey_v104.gba','rb').read()
J_=open(sys.argv[1],'rb').read()
u=lambda d,a: struct.unpack_from('<I',d,a)[0]
LO,HI=0x08FA0000,0x08FB8000
def isstr_start(d,o):
    return o==0 or d[o-1]==0xFF
def s_at(d,o):
    j=d.index(b'\xff',o); return d[o:j]
def latin(b):
    return sum(1 for x in b if 0xBB<=x<=0xEE)
res={}
def check(lit_addr, en_ptr, jp_ptr, how):
    o=en_ptr-0x08000000; oj=jp_ptr-0x08000000
    if not (0<=oj<len(J_)): return
    eb=s_at(E_,o); jb=s_at(J_,oj)
    if latin(eb)<3: return
    if eb==jb:
        res.setdefault(o,[]).append((hex(lit_addr),how))
for a in list(range(0,0x400000,4))+list(range(0x1FF0000,0x2000000,4)):
    v=u(E_,a)
    if LO<=v<HI and isstr_start(E_,v-0x08000000):
        check(a,v,u(J_,a),'ptr')
# anchor + adds
for a in range(0,0x400000,2):
    h=E_[a]|E_[a+1]<<8
    if (h&0xF800)!=0x4800: continue
    rd=(h>>8)&7; la=((a+4)&~3)+4*(h&0xFF); v=u(E_,la)
    if not (LO<=v<HI): continue
    for k in range(1,16):
        b=a+2*k; i=E_[b]|E_[b+1]<<8
        if (i&0xF800)==0x3000 and ((i>>8)&7)==rd:
            t=v+(i&0xFF)
            if isstr_start(E_,t-0x08000000):
                # in JP, if anchor unchanged, string at same place
                check(b,t,u(J_,la)+(J_[b]&0xFF) if (J_[b+1]&0xF8)==0x30 else t,'anchor')
            break
        if (i&0xF800)==0x4800 and ((i>>8)&7)==rd: break
for o in sorted(res):
    print(hex(o),repr(dec(s_at(E_,o))),res[o][:3])
print(len(res))
