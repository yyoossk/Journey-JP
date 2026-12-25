import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,os; sys.path.insert(0,f'{JJP_TK}/colon/lib'); from j import *
open(f'{JJP_SCR}/colon/rwq.txt','w').write('08F85800 08F85B10\n')
for name,seq in [('sel',['select']),('l',['start','l']),('r',['start','r']),('sel2',['start','select'])]:
    j=J(f'{JJP_SCR}/final_a/ss/team.jp.ss'); j.g.rwatch(f'{JJP_SCR}/colon/rwq.txt')
    for k in seq: j.press(k,90)
    j.run(60); j.shot('q_'+name)
    print(name,j.g.rlog(f'{JJP_SCR}/colon/rlq.txt')); j.g.close()
