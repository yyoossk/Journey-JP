import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import struct,sys
def walk(g,tmp=f'{JJP_SCR}/sv5/_hp.bin'):
    m=g.read(0x2000000,0x40000,tmp=tmp)
    # find candidate heap start: block whose prev==self
    for o in range(0,0x40000,4):
        if struct.unpack_from('<H',m,o+2)[0]==0xA3A3:
            p=struct.unpack_from('<I',m,o+8)[0]
            if p==0x2000000+o: start=o; break
    out=[]; o=start; seen=0
    while True:
        f,mg,sz,pv,nx=struct.unpack_from('<HHIII',m,o)
        out.append((0x2000000+o,f&1,sz&0x3FFFF,mg==0xA3A3))
        if mg!=0xA3A3: break
        o=nx-0x2000000; seen+=1
        if o==start or seen>500: break
    return out
if __name__=='__main__':
    g=GBA(sys.argv[1]); g.load_state(sys.argv[2]); g.run(2)
    for b in walk(g): print(hex(b[0]),b[1],hex(b[2]),b[3])
