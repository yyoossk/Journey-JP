# おいた 場所を 見る（ずらした もの）
from k import *
import json, sys
J = json.load(open('/home/claude/Journey-JP/tools_ja/kit_f_master.json'))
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
