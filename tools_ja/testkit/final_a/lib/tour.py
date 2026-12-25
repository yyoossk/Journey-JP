import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from fa import *
# usage: tour.py ver state prefix "keys with . for shot"
v,st,pre,seq=sys.argv[1:5]; g=G(v,st); n=0
for t in seq.split():
    if t=='.': g.sh('%s%02d'%(pre,n)); n+=1; continue
    if t.startswith('save:'): g.st(t[5:]); continue
    g.keys(t,int(sys.argv[5]) if len(sys.argv)>5 else 40)
print(v,n)
