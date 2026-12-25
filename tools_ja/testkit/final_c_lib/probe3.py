import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
g=GBA(f'{JJP_ROOT}/roms/journey_v105.gba',sav=f'{JJP_SCR}/final_c/sav/_p.sav'); g.load_state(f'{JJP_SCR}/final_c/ss/e_en.ss')
for p in (0x200a368,0x20265d4,0x202d964,0x2025a7c,0x2023f78):
    print(hex(p), g.read(p,24,tmp=f'{JJP_SCR}/final_c/_p3.bin').hex())
ew=g.read(0x2000000,0x40000,tmp=f'{JJP_SCR}/final_c/_p1.bin')
import re
for m in re.finditer(bytes([0xBB,0xD5,0xFF]),ew): print('name at',hex(0x2000000+m.start()))
