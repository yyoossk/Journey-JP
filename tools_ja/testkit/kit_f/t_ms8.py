# おいた 場所を 見る（ずらした もの）
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from k import *
import json, sys
J = json.load(open(f'{JJP_ROOT}/tools_ja/kit_f_master.json'))
want = sys.argv[1].split(',')
m = M('home', ('jp',), 'ms8')
m.setflag(0x82C)
for p in J['place']:
    key = J['trainers'].get(str(p['sp']), {}).get('key', str(p['sp']))
    if key in want or p['map'] in want:
        m.warp(p['g'], p['n'], p['x'], p['y'] + 2, wait=150)
        m.keys('.')
        print(p['map'], key, p['x'], p['y'], m.loc())
        m.load('home'); m.setflag(0x82C)
m.flush('ms8', 4)
