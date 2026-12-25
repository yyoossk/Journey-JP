import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,os; sys.path.insert(0,f'{JJP_TK}/colon/lib'); from j import *
j=J(f'{JJP_SCR}/final_a/ss/team.jp.ss'); j.run(5)
h=j.rd(MAPH,0x1c)
d=ROMD
for gi in range(-40,42):
    gp=u32(0x133ca1c+4*gi)-0x8000000
    if not 0<=gp<len(d): continue
    for n in range(100):
        v=u32(gp+4*n)-0x8000000
        if 0<=v<len(d)-0x1c and d[v:v+0x1c]==h: print('found idx',gi,n)
