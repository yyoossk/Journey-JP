import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import struct,sys,random
S={l.split()[0]:int(l.split()[1],16) for l in open(f'{JJP_SCR}/sv5/syms.txt')}
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/b7.sav'); g.load_state(f'{JJP_SCR}/sv5/base7.ss'); g.run(2)
BUF=0x0203F800
sb1=g.r32(0x30054DC)
for i in range(6):
    src=sb1+0x238+100*i
    orig=g.read(src,80,tmp=f'{JJP_SCR}/sv5/_o.bin')
    g.call(0x8000000+S['Box21_Pack'], src, BUF)
    g.call(0x8000000+S['Box21_Unpack'], BUF, BUF+0x100)
    back=g.read(BUF+0x100,80,tmp=f'{JJP_SCR}/sv5/_b.bin')
    print(i, orig==back, orig[:4].hex(), [k for k in range(80) if orig[k]!=back[k]][:10])
