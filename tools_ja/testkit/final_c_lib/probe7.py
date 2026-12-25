import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
g=GBA(f'{JJP_ROOT}/roms/journey_v105.gba',sav=f'{JJP_SCR}/final_c/sav/_p.sav'); g.load_state(f'{JJP_SCR}/final_c/ss/e_en.ss')
def snap():
    iw=g.read(0x3000000,0x8000,tmp=f'{JJP_SCR}/final_c/_p2.bin')
    return {o:struct.unpack_from('<I',iw,o)[0] for o in range(0,0x8000,4)}
a=snap(); g.press('start'); g.run(40); g.press('a'); g.run(120); b=snap()
for o in a:
    if a[o]!=b[o] and 0x8000000<a[o]<0x8400000 and 0x8000000<b[o]<0x8400000: print(hex(0x3000000+o),hex(a[o]),hex(b[o]))
g.shot(f'{JJP_SCR}/final_c/_p7.png')
