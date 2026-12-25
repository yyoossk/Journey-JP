import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from j import *
from fa import big
j=J(f'{JJP_SCR}/final_a/ss/v39_4.jp.ss')
for i in range(4): j.press('b',30)
j.g.hold('down'); j.g.run(40); j.g.hold('none'); j.g.run(200)
print(j.loc(), j.ow())
j.save(f'{JJP_SCR}/final_a/ss/vout.jp.ss')
g=j.g; s1=j.sb1(); k=g.r32(g.r32(SB2P)+0xAC)
print('steps',g.r32(s1+0x1590+20)^k)
g.w32(s1+0x1590+20,498^k)
fs=[]
for d in ('down','up','down','up'):
    j.step(d); fs.append(j.shot('as_%s'%len(fs)))
    for t in range(6):
        g.run(20); fs.append(j.shot('as_%d'%len(fs)))
print('steps',g.r32(s1+0x1590+20)^k, j.pos())
big(fs,f'{JJP_SCR}/final_a/pairs/_as.png',cols=7,scale=1)
