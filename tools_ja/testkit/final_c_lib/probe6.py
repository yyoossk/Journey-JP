import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
g=GBA(f'{JJP_ROOT}/roms/journey_v105.gba',sav=f'{JJP_SCR}/final_c/sav/_p.sav'); g.load_state(f'{JJP_SCR}/final_c/ss/e_en.ss')
iw=g.read(0x3000000,0x8000,tmp=f'{JJP_SCR}/final_c/_p2.bin')
for o in range(0,0x8000-8,4):
    if struct.unpack_from('<ii',iw,o)==(0x27,0x22): print('lay',hex(0x3000000+o),iw[o:o+12].hex())
print(g.read(0x2003278,0x24,tmp=f'{JJP_SCR}/final_c/_p3.bin').hex())
# party count: find 01 just before party candidates
for a in (0x2005568,):
    print(g.read(a-8,0x70,tmp=f'{JJP_SCR}/final_c/_p3.bin').hex())
ew=g.read(0x2000000,0x40000,tmp=f'{JJP_SCR}/final_c/_p1.bin')
