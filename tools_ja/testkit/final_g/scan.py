# sweep_g.py の ログを まとめて 点検する：英字の 列・ふめいの 字・行の 幅・行の 数・もどれない
#   python3 scan.py [ログの フォルダ] [幅の しきい値]
import sys, json, glob, os, re
D = sys.argv[1] if len(sys.argv) > 1 else '/tmp/final_g/log'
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
