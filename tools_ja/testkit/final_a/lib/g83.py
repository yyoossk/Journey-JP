import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from fa import *; from scr import *
g=G('jp','b11')
run_script(g,b'\x44'+struct.pack('<HH',12,3),0)
g.st('pre12')
k=0
while True:
    g.bp(0,500,'/dev/null'); k+=1
    if g.rd(0x3006A18,4).hex().startswith('0350'): break
print('chunk',k)
g.load_state(SS+'/pre12.jp.ss')
g.bp(0,500*(k-1),'/dev/null')
pcs=[]
for i in range(600):
    pcs.append((g.pc(),int(g.cmd('reg',14),16),int(g.cmd('reg',13),16)))
    if g.rd(0x3006A18,4).hex().startswith('0350'): break
    g.bp(0,1,'/dev/null')
for p in pcs[-60:]: print('%08X lr %08X sp %08X'%p)
