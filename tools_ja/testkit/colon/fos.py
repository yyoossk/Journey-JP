import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,os; sys.path.insert(0,f'{JJP_TK}/colon/lib'); from j import *
tag=sys.argv[1]
j=J(f'{JJP_SCR}/final_a/ss/team.jp.ss')
j.warp(46,4,12,4,wait=300)
for _ in range(20):
    if j.ow(): break
    j.run(60)
print(j.loc())
j.face('up'); j.press('a',120)
for k in range(10):
    j.shot('%s_%02d'%(tag,k)); j.press('a',90)
