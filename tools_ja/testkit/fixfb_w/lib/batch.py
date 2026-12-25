import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,subprocess
sys.path.insert(0,f'{JJP_TK}/fixfb_w/lib'); from j import map_warps, first_obj
st=sys.argv[1]
for spec in sys.argv[2:]:
    name,sp=spec.split('=')
    v=list(map(int,sp.split(',')))
    if len(v)==2:
        ws=map_warps(*v)
        if v[0]==37:
            ws=[w for w in ws if w[5]>=40] or ws
        if ws: v+=[ws[0][0],ws[0][1]]
        else:
            o=first_obj(*v); v+=[o[0],o[1]+1]
    r=subprocess.run(['timeout','900','python3',f'{JJP_TK}/fixfb_w/lib/sweep.py',st,name,','.join(map(str,v))],capture_output=True,text=True)
    print(name,v,r.returncode,r.stderr[-300:],flush=True)
