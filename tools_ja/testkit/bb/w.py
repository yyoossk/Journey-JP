import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness'); sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
from gba import GBA
import charmap
g=GBA('/tmp/battle.gba'); g.load_state('/tmp/bb/editor.ss')
def W(font,s,jp=True):
    b=charmap.enc(s,jp)+b'\xff'
    for i,x in enumerate(b): g.w8(0x0203FE00+i,x)
    return int(g.call(0x08275225,font,0x0203FE00,0).split()[0],16)
for s in ['Stat','EVs','IVs','EVs(L)']: print('en',s,W(0xC,s,False))
for s in ['のうりょく','ステータス','どりょくち','こたいち','どりょく','こたい','じつすうち','ちから','どりょく(L)','どりょくち(L)']: print(s,W(0xC,s))
for s in ['Nature','せいかく','とくせい']: print('B',s,W(0xB,s, s.isascii()==False))
for s in ['Party','Box','てもち','ボックス','Save','けってい','セーブ']: print('7',s,W(7,s, not s.isascii()))
for s in ['ステ','のうりょく','めざパ タイプ','めざめるパワー','せいかく','HP Type']: print('hdr7',s,W(7,s, not s.isascii()))
print('----')
for f in (7,0xC,0xB,1,0,8):
    print(f,[ (s,W(f,s)) for s in ['じっすう','どりょく','こたい','どりょく(L)','どりょくL','こたいち','どりょくち','のうりょく','ステータス']])
