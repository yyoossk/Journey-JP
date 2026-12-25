import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
for tag,rom in (('jp',f'{JJP_SCR}/jpfinal1.gba'),('en',f'{JJP_ROOT}/roms/journey_v105.gba')):
    g=GBA(rom,sav=f'{JJP_SCR}/final_c/sav/_p.sav'); g.load_state(f'{JJP_SCR}/final_c/ss/e_%s.ss'%tag)
    ew=g.read(0x2000000,0x40000,tmp=f'{JJP_SCR}/final_c/_p1.bin'); iw=g.read(0x3000000,0x8000,tmp=f'{JJP_SCR}/final_c/_p2.bin')
    nm=bytes([0xBB,0xD5,0xFF]) if tag=='en' else None
    # find party: species 1 Bulbasaur after decode is hard; look for level byte at 0x54 =5 and maxhp; use OT name at +0x14
    print(tag,'SB1',hex(struct.unpack_from('<I',iw,0x54dc)[0]),'SB2',hex(struct.unpack_from('<I',iw,0x54d8)[0]))
    # IWRAM pointers into EWRAM near 0x30054xx
    for o in range(0x5000,0x5800,4):
        v=struct.unpack_from('<I',iw,o)[0]
        if 0x2000000<=v<0x2040000: print('  iw',hex(0x3000000+o),hex(v))
    g.close()
