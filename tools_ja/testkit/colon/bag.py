import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,os; sys.path.insert(0,f'{JJP_TK}/colon/lib'); from j import *
j=J(f'{JJP_SCR}/final_a/ss/team.jp.ss')
open(f'{JJP_SCR}/colon/rw.txt','w').write('08FA76A4 08FA76AE\n')
j.g.rwatch(f'{JJP_SCR}/colon/rw.txt')
j.press('start',60); j.shot('bag_0')
for k in sys.argv[1].split():
    j.press(k,60)
j.shot('bag_1')
for p in range(10):
    j.press('right',60); j.shot('bag_p%d'%p)
    for _ in range(12): j.press('down',10)
    j.shot('bag_q%d'%p)
n=j.g.rlog(f'{JJP_SCR}/colon/rl.txt'); print('reads',n)
