import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,os; sys.path.insert(0,f'{JJP_TK}/colon/lib'); from j import *
for sp in (0xca,0x112,0x135,0x25f):
    j=J(f'{JJP_SCR}/final_a/ss/team.jp.ss'); j.g.rwatch(f'{JJP_SCR}/colon/rwq.txt')
    j.script(bytes([0x25,sp&0xff,sp>>8,0x27,0x02]))
    for k in range(3): j.run(80); j.shot('q2_%x_%d'%(sp,k))
    print(hex(sp),j.g.rlog(f'{JJP_SCR}/colon/rlq_%x.txt'%sp)); j.g.close()
