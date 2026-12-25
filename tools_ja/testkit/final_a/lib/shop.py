import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from j import *
from fa import big
j=J(f'{JJP_SCR}/final_a/ss/m39_3.jp.ss')
r=j.walkto((4,3)); j.face('left'); fs=[]; j.press('a',60); fs.append(j.shot('sh1'))
print(r)
seq='A . A w . D . D . D . D . D . D . D . D . D . D . D . D . D . A . U . A . A . A . B . B . B . D A . . B . B . B .'.split() if False else 'A . A . D . D . D . D . D . D . D . D . D . D . D . D . D . D . D . A . A . U . A . A . B . B . B . B . B .'.split()
seqx=' . D . D . D . D . D . D . D . D . D . D . D . D . A . U . A . A . A . B . B . B . D A . . B . B . B .'.split()
k=0
for t in seq:
    if t=='.': fs.append(j.shot('sh2_%02d'%k)); k+=1
    else: j.press({'A':'a','B':'b','D':'down','U':'up'}[t],40)
j.save(f'{JJP_SCR}/final_a/ss/shop.jp.ss')
big(fs,f'{JJP_SCR}/final_a/pairs/_shop.png',cols=6,scale=1)
