# sweep_g.py の 画面から、会話の 窓 いがいの 窓（メニュー・はい／いいえ・ショップ など）が 出た 画面だけを あつめて シートに する
#   python3 ui.py [ログの フォルダ] [出力の 名前]
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, json, glob, hashlib
from PIL import Image, ImageChops
D = sys.argv[1] if len(sys.argv) > 1 else f'{JJP_SCR}/final_g/log'
OUT = sys.argv[2] if len(sys.argv) > 2 else f'{JJP_SCR}/final_g/ui'
picks = []; seen = set()
for f in sorted(glob.glob(D + '/*_jp.jsonl')):
    for l in open(f):
        r = json.loads(l)
        sh = [s for s in r['shots'] if '_bt_' not in s]
        if not sh: continue
        base = Image.open(sh[0]).convert('RGB')
        for s in sh[1:]:
            im = Image.open(s).convert('RGB')
            top = ImageChops.difference(im.crop((0, 0, 240, 110)), base.crop((0, 0, 240, 110))).convert('L')
            n = sum(1 for p in top.getdata() if p > 40)
            if n < 2500: continue
            h = hashlib.md5(im.crop((0, 0, 240, 110)).tobytes()).hexdigest()
            if h in seen: continue
            seen.add(h); picks.append((s, r['map'], r['ti']))
print(len(picks))
per = 42
for p in range(0, len(picks), per):
    W = Image.new('RGB', (6 * 242, 7 * 162), (60, 60, 60))
    for i, (s, mp, ti) in enumerate(picks[p:p + per]):
        W.paste(Image.open(s), ((i % 6) * 242, (i // 6) * 162))
    W.save('%s_%d.png' % (OUT, p // per))
    with open('%s_%d.txt' % (OUT, p // per), 'w') as fo:
        for i, (s, mp, ti) in enumerate(picks[p:p + per]): fo.write('%d %s %d %s\n' % (i, mp, ti, s))
