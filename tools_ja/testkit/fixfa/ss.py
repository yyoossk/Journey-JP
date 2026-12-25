import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/fixfa'); from fa import *
fs=[]
for st in sys.argv[2].split(','):
    for v in sys.argv[1].split(','):
        g=G(v,st); g.run(int(sys.argv[3]) if len(sys.argv)>3 else 30); fs.append(g.sh('ss_'+st)); g.close()
big(fs,f'{JJP_SCR}/fixfa/_ss.png',len(sys.argv[1].split(',')),1)
