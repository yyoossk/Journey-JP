import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
g=GBA(f'{JJP_ROOT}/roms/journey_v104.gba'); g.load_state('t/en_m.ss'); g.run(1)
p2=g.r32(0x30054d8); p1=g.r32(0x30054dc)
for nm,p,n in (('sb1',p1,0x3e00),('sb2',p2,0xf00)):
    d=g.read(p,n)
    # find arrays: look for byte 0x01 or 0x0f patterns with seen=5 (popcount 5) at species 1..? print offsets with popcount sum over 8 bytes in [1,8] and followed by 40 zero bytes
    for o in range(0,n-64):
        blk=d[o:o+8]
        pc=sum(bin(b).count('1') for b in blk)
        if d[o]!=0 and pc in (1,4,5) and d[o+8:o+48]==bytes(40) and (o==0 or d[o-1]==0):
            print(nm,hex(o),blk.hex(),pc)
