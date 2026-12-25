import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
from lib4 import *
import struct,sys
def snap(N):
    g=GBA(f'{JJP_SCR}/sv5/my.gba',sav=f'{JJP_SCR}/sv5/bag.sav'); g.load_state(f'{JJP_SCR}/sv5/j1.ss'); g.run(5)
    sb1=g.r32(SB1P)
    for o in range(0x1A90,0x1E00,4): g.w32(sb1+o,0)
    g.w32(sb1+0x1A90,0x58455449)
    for i in range(N): setslot(g,'items',i,1+i,1+i)
    g.press('START'); g.run(60); g.press('DOWN'); g.run(20); g.press('DOWN'); g.run(20); g.press('A'); g.run(150)
    m=g.read(0x2000000,0x40000,tmp=f'{JJP_SCR}/sv5/_e.bin')+g.read(0x3000000,0x8000,tmp=f'{JJP_SCR}/sv5/_i.bin')
    g.close(); return m
A,B=int(sys.argv[1]),int(sys.argv[2])
a=snap(int(sys.argv[1])); b=snap(int(sys.argv[2]))
for o in range(0,len(a)-1):
    x=a[o]|a[o+1]<<8; y=b[o]|b[o+1]<<8
    if (x,y) in ((A,B),(A+1,B+1)) or (a[o],b[o]) in ((A,B),(A+1,B+1)):
        base=0x2000000+o if o<0x40000 else 0x3000000+o-0x40000
        print(hex(base),a[o],b[o],x,y)
