import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import json,sys,re
D=json.load(open('work/fr_us_jp.json'))
M=json.load(open(f'{JJP_SCR}/jw/maps.json'))
def n(s): return re.sub(r'\s+',' ',s.lower().replace('’',"'").replace('\\n',' ').replace('\\l',' ').replace('\\p',' ')).strip()
N={}
for k,v in D.items(): N.setdefault(n(k),v)
for k,v in M.items(): N.setdefault(n(k),v)
name=sys.argv[1]
import importlib.util
exec(open(f'{JJP_TK}/jw/tr.py').read().split("cmd=sys.argv[1]")[0])
src=parse(f'tr/src/{name}.txt'); ja=dict(parse(f'tr/ja/{name}.txt'))
hit=0
for k,v in src:
    if k in ja: continue
    if n(v) in N: hit+=1; print(f'{k}\t{v}\t{N[n(v)]}')
print('hits',hit,file=sys.stderr)
