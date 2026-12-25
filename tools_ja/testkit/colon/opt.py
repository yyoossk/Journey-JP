import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,os; sys.path.insert(0,f'{JJP_TK}/colon/lib'); from j import *
t=sys.argv[1]; j=J(f'{JJP_SCR}/final_a/ss/team.jp.ss')
j.press('start',60)
j.press('up',30)
j.shot('op_%s_0'%t); j.press('a',120); j.shot('op_%s_1'%t)
for k in range(2,6):
    for _ in range(6): j.press('down',10)
    j.shot('op_%s_%d'%(t,k))
j.press('r',40); j.shot('op_%s_6'%t); j.press('r',40); j.shot('op_%s_7'%t)
