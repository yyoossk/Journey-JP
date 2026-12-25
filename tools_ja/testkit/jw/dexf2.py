import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
g=GBA(f'{JJP_ROOT}/roms/journey_v104.gba'); g.load_state('t/en_m.ss'); g.run(1)
d=g.read(0x2000000,0x40000)
N=0xa6
for o in range(0,len(d)-N):
    if d[o]&1 and (o==0 or True):
        blk=d[o:o+N]
        pc=sum(bin(b).count('1') for b in blk)
        if pc==5 and d[o+N:o+N+8]!=b'' :
            print(hex(0x2000000+o), blk[:24].hex(), [i*8+j for i,b in enumerate(blk) for j in range(8) if b>>j&1])
