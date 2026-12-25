import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
J=GBA(f'{JJP_SCR}/jpfinal1.gba',sav=f'{JJP_SCR}/final_c/sav/_p.sav'); J.load_state(f'{JJP_SCR}/final_c/ss/e_jp.ss')
h=J.read(0x2005298,0x1c,tmp=f'{JJP_SCR}/final_c/_p3.bin'); print('jp hdr',h.hex())
lay=struct.unpack_from('<I',h,0)[0]; print('jp lay',J.read(lay,8,tmp=f'{JJP_SCR}/final_c/_p3.bin').hex())
print('jp obj0',J.read(0x200495c,0x24,tmp=f'{JJP_SCR}/final_c/_p3.bin').hex())
print('jp lay3002818',J.read(0x3002818,12,tmp=f'{JJP_SCR}/final_c/_p3.bin').hex())
g=GBA(f'{JJP_ROOT}/roms/journey_v105.gba',sav=f'{JJP_SCR}/final_c/sav/_p.sav'); g.load_state(f'{JJP_SCR}/final_c/ss/e_en.ss')
ew=g.read(0x2000000,0x40000,tmp=f'{JJP_SCR}/final_c/_p1.bin')
rom=open(f'{JJP_ROOT}/roms/journey_v105.gba','rb').read()
for o in range(0,0x40000-0x1c,4):
    p=struct.unpack_from('<IIII',ew,o)
    if all(0x8000000<=x<0xA000000 for x in p[:2]) and p[0]&3==0:
        L=p[0]-0x8000000
        w,hh=struct.unpack_from('<ii',rom,L)
        if (w,hh)==struct.unpack('<ii',J.read(lay,8,tmp=f'{JJP_SCR}/final_c/_p3.bin')): print('en hdr?',hex(0x2000000+o),[hex(x) for x in p])
# player obj: find obj with x,y = jp coords
jx=J.read(0x200495c+0x10,4,tmp=f'{JJP_SCR}/final_c/_p3.bin')
iw=g.read(0x3000000,0x8000,tmp=f'{JJP_SCR}/final_c/_p2.bin')
for o in range(0,0x40000-4,4):
    if ew[o:o+4]==jx: print('pos match ew',hex(0x2000000+o-0x10))
