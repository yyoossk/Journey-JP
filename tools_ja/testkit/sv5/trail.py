import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/ngx.sav'); g.load_state(f'{JJP_SCR}/sv5/pre5.ss')
# run until 22nd hit of 0x81FED8A
hits=0;steps=0
while hits<22:
    n=g.bp(0x81FED8A, 1, f'{JJP_SCR}/sv5/_b.txt'); steps+=1
    if g.pc()==0x81FED8A: hits+=1
print('steps',steps)
trail=[]
for k in range(12000):
    pc=g.pc(); trail.append(pc)
    if pc<0x8000000 and pc not in range(0x3000000,0x3008000): break
    g.bp(0x1,1,f'{JJP_SCR}/sv5/_b.txt')
# compress
out=[];last=None
for p in trail:
    if last is None or not (0<=p-last<=4): out.append(p)
    last=p
print(len(trail)); print(' '.join(hex(x) for x in out[:120]))
