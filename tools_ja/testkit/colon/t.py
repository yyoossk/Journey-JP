import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,os; sys.path.insert(0,f'{JJP_TK}/colon/lib'); from j import *
for st in [f'{JJP_SCR}/final_a/ss/team.jp.ss',f'{JJP_SCR}/final_b/jp_tr8.ss',f'{JJP_SCR}/final_a/ss/team2.jp.ss',f'{JJP_SCR}/final_a/ss/gv850.jp.ss']:
    j=J(st); j.run(5)
    print(st,j.loc(),j.ow(),hex(j.g.r32(CB2)),j.g.r8(0x3002009),j.g.r8(0x3002008))
    j.g.close()
