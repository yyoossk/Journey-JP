# sweep_g.py の ログを まとめて 点検する：英字の 列・ふめいの 字・行の 幅・行の 数・もどれない
#   python3 scan.py [ログの フォルダ] [幅の しきい値]
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, json, glob, os, re
D = sys.argv[1] if len(sys.argv) > 1 else f'{JJP_SCR}/final_g/log'
WMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 200
n = nt = 0; allw = []
for f in sorted(glob.glob(D + '/*_jp.jsonl')):
    for l in open(f):
        r = json.loads(l); n += 1
        tag = '%s[%d] %s lid%d (%d,%d)' % (r['map'], r['ti'], r['kind'], r['lid'], r['x'], r['y'])
        if r['back'] is not True:
            print('BACK', tag, r['back'], r.get('cb2'))
        elif r.get('moved') is False:
            print('STUCK?', tag)
        if r['kind'] == 'o' and not r['texts'] and not r.get('battle'):
            print('NOTEXT', tag, 'tries', r.get('tries'))
        for t in r['texts']:
            nt += 1
            s = t['s']; allw += t['w']
            if t['lat']: print('LATIN', tag, t['lat'], '|', s[:120])
            if t['unk']: print('UNK', tag, t['unk'], '|', s[:120])
            if t['w'] and max(t['w']) > WMAX: print('WIDE', tag, max(t['w']), '|', s[:160])
            # 1 ページに 3 行 以上（\n が 2 つ。\l は スクロールなので よい）
            for pg in s.split('\\p'):
                if pg.count('\\n') >= 2: print('LINES', tag, '|', pg[:120])
print('records', n, 'texts', nt, 'maxw', max(allw) if allw else None)
