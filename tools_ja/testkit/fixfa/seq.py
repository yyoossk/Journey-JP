import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/fixfa'); from fa import *
# usage: seq.py name state "keys|keys|keys"  -> shots name00.. for each segment, both versions
name,state,segs=sys.argv[1],sys.argv[2],sys.argv[3].split('|')
vs=sys.argv[4].split(',') if len(sys.argv)>4 else ['jp','en']
fs=[]
for i,sg in enumerate(segs):
    for v in vs: pass
gs={v:G(v,state) for v in vs}
for v,g in gs.items(): g.run(300)
for i,sg in enumerate(segs):
    for v,g in gs.items():
        g.keys(sg); g.run(40); fs.append(g.sh('%s%02d'%(name,i)))
big(fs,f'{JJP_SCR}/fixfa/_%s.png'%name,len(vs),2 if len(segs)<4 else 1)
