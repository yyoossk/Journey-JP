import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
from lib4 import *
import heap,sys
ROM=sys.argv[1] if len(sys.argv)>1 else f'{JJP_SCR}/sv5/my.gba'
NI,NT=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (220,226)
g=GBA(ROM,sav=f'{JJP_SCR}/sv5/bag.sav'); g.load_state(f'{JJP_SCR}/sv5/base5.ss'); g.run(5)
sb1=g.r32(SB1P)
for o in range(0x1A90,0x1E00,4): g.w32(sb1+o,0)
for o in range(0x36A0,0x3930,4): g.w32(sb1+o,0)
for i in range(7): g.w8(sb1+0x1D12+i,0xFF)
def openbag(first=False):
    g.press('START'); g.run(60)
    if first: g.press('DOWN'); g.run(20); g.press('DOWN'); g.run(20)
    g.press('A'); g.run(120)
def closebag():
    g.press('B'); g.run(90); g.press('B'); g.run(60)
openbag(True); g.shot(f'{JJP_SCR}/sv5/bz.png'); closebag()
sb1=g.r32(SB1P)
print('magic', hex(g.r32(sb1+0x1A90)), hex(g.r32(sb1+0x36A0)), g.read(sb1+0x1D10,12,tmp=f'{JJP_SCR}/sv5/_q.bin').hex())
for i in range(NI): setslot(g,'items',i,1+i%200,1+i)
for i in range(NT): setslot(g,'tm',i,1+i,1+i)
openbag()
g.shot(f'{JJP_SCR}/sv5/b0.png')
g.hold('UP'); g.run(8); g.hold('none'); g.run(30)   # 上でいちばん下へ回る
g.shot(f'{JJP_SCR}/sv5/b1.png')
g.press('RIGHT'); g.run(60); g.press('RIGHT'); g.run(60); g.press('RIGHT'); g.run(60)
g.shot(f'{JJP_SCR}/sv5/b2.png')
g.press('UP'); g.run(40); g.shot(f'{JJP_SCR}/sv5/b3.png')
g.press('UP'); g.run(40); g.shot(f'{JJP_SCR}/sv5/b4.png')
bad=[b for b in heap.walk(g) if not b[3]]
print('heap ok' if not bad else ('HEAP BAD',bad))
for b in heap.walk(g): print(hex(b[0]),b[1],hex(b[2]))
g.save_state(f'{JJP_SCR}/sv5/bagtest.ss')
g.close()
