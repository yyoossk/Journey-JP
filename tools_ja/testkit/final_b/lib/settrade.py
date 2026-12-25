import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/final_b/lib'); from j import *; from team import make, PARTY
st,out,sp=sys.argv[1],sys.argv[2],int(sys.argv[3])
j=J(st); base=j.rd(PARTY,100)
b=make(0,sp,[33,0,0,0],base,ROMD)
for i,c in enumerate(b): j.g.w8(PARTY+i,c)
print(j.g.call(0x081EDDF1,PARTY)); j.run(5); j.save(out)
