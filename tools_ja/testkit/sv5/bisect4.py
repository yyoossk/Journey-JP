import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import struct
g2=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/ngx.sav'); g2.load_state(f'{JJP_SCR}/sv5/pre5.ss')
g2.bp(0x1, 40000+9640, f'{JJP_SCR}/sv5/_b.txt')
for k in range(14):
    pc=g2.pc(); sp=int(g2.cmd('reg',13),16)
    st=g2.read(sp,24,tmp=f'{JJP_SCR}/sv5/_s.bin')
    print(hex(pc),'sp',hex(sp),[hex(x) for x in struct.unpack('<6I',st)], 'lr',g2.cmd('reg',14))
    g2.bp(0x1,1,f'{JJP_SCR}/sv5/_b.txt')
