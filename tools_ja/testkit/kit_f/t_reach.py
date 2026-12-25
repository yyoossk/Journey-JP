# マスタートレーナー 151 人（と あんないの 子）に 歩き・なみのりで 話しかけられるか、通り道を ふさいでいないか
#   python3 -I t_reach.py [機能を 入れた ROM（work/scratch/kv.gba）] [英語版 v1.0.4]
#   ・ROM の マップの 人の 表から フラグ 0x368 の 人を さがし、マサラから たどれる となりの マスから 話せるか
#   ・英語版で たどれる マスが、人を おいた せいで たどれなく なって いないか
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reach_ms as RM
JP = sys.argv[1] if len(sys.argv) > 1 else f'{JJP_SCR}/kv.gba'
EN = sys.argv[2] if len(sys.argv) > 2 else f'{JJP_ROOT}/roms/journey_v104.gba'
J = json.load(open(os.path.join(RM.TOOLS, 'kit_f_master.json')))
W = RM.World(open(JP, 'rb').read())
seen = W.from_pallet()
by = RM.index(seen)
maps = {s[:2] for s in seen}
bad, n = [], 0
for p in J['place']:
    m = W.map(p['g'], p['n'])
    ob = [o for o in m['objs'] if (o['x'], o['y']) == (p['x'], p['y']) and o['flag'] == RM.F_HIDE]
    assert ob, p
    t = RM.talk_from(by, p['g'], p['n'], p['x'], p['y'], ob[0]['elev'])
    n += 1
    kinds = {k for _, _, k in t}
    if not t:
        bad.append(p)
    print('%3d %-34s (%3d,%3d) 高さ%d %s %s' % (p['sp'], p['map'], p['x'], p['y'], ob[0]['elev'], 'OK' if t else 'NG',
                                            '/'.join(sorted(kinds)) if t else ('マップには 行ける' if (p['g'], p['n']) in maps else 'マップに 行けない')))
for k, e in J['extra'].items():
    m = W.map(e['g'], e['n'])
    t = RM.talk_from(by, e['g'], e['n'], e['x'], e['y'], 3)
    print('extra', k, (e['x'], e['y']), 'OK' if t else 'NG')
    if not t: bad.append(e)
# ふさいでいないか（英語版で たどれる マスの うち、日本語版で たどれない もの。人を おいた マスは のぞく）
E = RM.World(open(EN, 'rb').read())
es = {s[:4] for s in E.from_pallet()}
js = {s[:4] for s in seen}
placed = {(p['g'], p['n'], p['x'], p['y']) for p in J['place']} | {(e['g'], e['n'], e['x'], e['y']) for e in J['extra'].values()}
objt = {(g_, n_, o['x'], o['y']) for (g_, n_) in {x[:2] for x in es - js} for o in (W.map(g_, n_) or {'objs': []})['objs']}
lost = sorted(es - js - placed - objt)                # 人・どうぐが 立つ マス そのものは のぞく
mapsm = {(p['g'], p['n']) for p in J['place']}
lost_m = [x for x in lost if x[:2] in mapsm]
print('マスター', n, '話せない', len(bad), '／ 英語版より たどれない マス（マスターの いる マップ）', len(lost_m))
for x in lost_m[:40]: print('  ふさいだ？', W.map(x[0], x[1]) and x)
sys.exit(1 if bad or lost_m else 0)
