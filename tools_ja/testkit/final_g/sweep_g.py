# 最終チェック G：マップの 人・看板に 全部 話しかけ、会話の 文（gStringVar4）を 読んで 点検する
#   JP_ROM=work/journey_jp.gba FE_SS=work/scratch/final_g/ss FE_SH=work/scratch/final_g/shots FE_SAV=work/scratch/final_g/sav \
#     python3 sweep_g.py 名前 グループ 番号 [x y] [版 jp|e5] [番号の しぼり 0,3,5]
#   x y を はぶくと ワープ 0 番へ。ログは $FE_SH/../log/<名前>_<版>.jsonl（1 人 1 行）
#   1 行： 人の 番号・場所・出た 文（日本語の よみ）・行の 幅（GetStringWidth）・英字の 列・ふめいの 字・もどれたか
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os, json, re, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f'{JJP_ROOT}/tools_ja')
from f import *
from charmap import decj, dec

STRV4 = {'jp': 0x0203B96C}
GSW = {'jp': 0x8275224}
TMP = FREE + 0x300          # 1 行を おいて 幅を はかる 所（0x203FF00〜）
LOG = os.path.join(os.path.dirname(SH), 'log')

a = sys.argv[1:]
name, grp, num = a[0], int(a[1]), int(a[2])
rest = a[3:]
if len(rest) >= 2 and re.match(r'^-?\d+$', rest[0]):
    x0, y0 = int(rest[0]), int(rest[1]); rest = rest[2:]
else:
    x0, y0 = -1, -1
ver = rest[0] if rest else 'jp'
only = set(rest[1].split(',')) if len(rest) > 1 else None

def strv4(m, t):
    if t not in STRV4: return b''
    b = m.rd(t, STRV4[t], 0x300)
    return b[:b.index(0xFF)] if 0xFF in b else b

def widths(m, t, b):
    """ページ（\\p）ごと・行（\\n \\l）ごとの 幅"""
    g = m.G[t]; out = []
    line = bytearray(); i = 0
    def flush():
        if not line: out.append(0); return
        for k, x in enumerate(bytes(line) + b'\xff'): g.w8(TMP + k, x)
        r = g.call(GSW[t], 2, TMP, 0)
        out.append(int(r.split()[0], 16))
    while i < len(b):
        x = b[i]
        if x in (0xFE, 0xFA, 0xFB):
            flush(); line = bytearray(); i += 1; continue
        if x == 0xFC:
            from charmap import FC_ARGS
            n = FC_ARGS[b[i + 1]] if i + 1 < len(b) and b[i + 1] < len(FC_ARGS) else 0
            line += b[i:i + 2 + n]; i += 2 + n; continue
        if x in (0xFD, 0xF9, 0xF8):
            line += b[i:i + 2]; i += 2; continue
        line.append(x); i += 1
    flush()
    return out

OK_LAT = {'PP', 'HP', 'Lv', 'TM', 'HM', 'ID', 'PC', 'SELECT', 'START', 'OK', 'EV', 'IV', 'NPC', 'GB', 'TV', 'BOX', 'Ⓐ', 'Ⓑ'}
def check(s):
    lat = [w for w in re.findall(r'[A-Za-z][A-Za-z\'.]{2,}', s) if w not in OK_LAT]
    unk = [c for c in re.findall(r'\{([0-9A-F]{2})\}', s)]
    return lat, unk

m = M('home2', (ver,), name)
g = m.G[ver]
m.warp(grp, num, x0, y0, wid=0 if x0 < 0 else 0xFF)
m.keys('B B')
m.save('map_' + name)
if x0 < 0:
    x0, y0 = m.pos(ver); x0 -= 7; y0 -= 7
ev = map_events(m, ver)
live = {o['lid'] for o in objs_live(m, ver)}
L = layout(m, ver)
targets = []
for o in ev['objs']:
    if o['lid'] in live or not (o['flag'] and m.getflag(ver, o['flag'])): targets.append(('o', o['lid'], o['x'], o['y']))
for b in ev['bgs']:
    if b['kind'] < 5: targets.append(('b', 0, b['x'], b['y']))
print(name, 'targets', len(targets), flush=True)
os.makedirs(LOG, exist_ok=True)
logf = open('%s/%s_%s.jsonl' % (LOG, name, ver), 'w')
def hsh(f): return hashlib.md5(Image.open(f).tobytes()).hexdigest()
rows = []
for ti, (kind, lid, tx, ty) in enumerate(targets):
    if only and str(ti) not in only: continue
    g.load_state('%s/map_%s_%s.ss' % (SS, name, ver)); g.run(1)
    rec = dict(map=name, grp=grp, num=num, ti=ti, kind=kind, lid=lid, x=tx, y=ty, texts=[], shots=[], back=None)
    FD = {'up': (0, -1), 'down': (0, 1), 'left': (-1, 0), 'right': (1, 0)}
    spot = None
    for tr in range(4):
        lv = objs_live(m, ver)
        occ = {(o['x'], o['y']) for o in lv}
        if kind == 'o':
            for o in lv:
                if o['lid'] == lid: tx, ty = o['x'], o['y']; occ.discard((tx, ty))
        spot = None
        for dx, dy, face in ((0, 1, 'up'), (-1, 0, 'right'), (1, 0, 'left'), (0, -1, 'down'), (0, 2, 'up'), (-2, 0, 'right'), (2, 0, 'left')):
            sx, sy = tx + dx, ty + dy
            if passable(L, sx, sy) and (sx, sy) not in occ:
                spot = (sx, sy, face); break
        if not spot: break
        m.warp(grp, num, spot[0], spot[1], wait=120)
        if kind != 'o': break
        cur = [o for o in objs_live(m, ver) if o['lid'] == lid]
        if not cur: break
        fx, fy = FD[spot[2]]
        dist = 2 if abs(tx - spot[0]) + abs(ty - spot[1]) == 2 else 1
        if (cur[0]['x'], cur[0]['y']) == (spot[0] + fx * dist, spot[1] + fy * dist): break
        tx, ty = cur[0]['x'], cur[0]['y']
    rec['tries'] = tr
    if not spot:
        rec['back'] = 'nospot'; logf.write(json.dumps(rec, ensure_ascii=False) + '\n'); continue
    g.press(spot[2], 3, 10); g.run(10)
    before = strv4(m, ver)
    bf = '%s/_base_%s_%d.png' % (SH, ver, os.getpid()); g.shot(bf)
    base = Image.open(bf).crop((0, 112, 240, 160)).tobytes()
    fs = []; seen = {before}; battle = False; had = False
    def boxed(f):
        px = Image.open(f).convert('RGB').crop((16, 124, 200, 150)).getdata()
        return sum(1 for p in px if p[0] > 235 and p[1] > 235 and p[2] > 235) > len(px) * 0.45
    def grab():
        b = strv4(m, ver)
        if b and b not in seen:
            seen.add(b)
            s = decj(b) if ver == 'jp' else dec(b)
            w = []   # 幅は あとで widths.py で（ここで 関数を よぶと 戦闘の はじめに リセットする）
            lat, unk = check(s)
            rec['texts'].append(dict(s=s, w=w, lat=lat, unk=unk, raw=b.hex()))
    for k in range(16):
        g.press('a', 6, 20); g.run(45)
        f = '%s/%s_%02d_%s_%02d.png' % (SH, name, ti, ver, k); g.shot(f); fs.append(f)
        grab()
        bx = boxed(f); had = had or bx
        if k > 0 and m.in_ow(ver) and ((had and not bx) or Image.open(f).crop((0, 112, 240, 160)).tobytes() == base): break
        if not m.in_ow(ver) and k > 0:
            g.run(200)
            if not m.in_ow(ver):
                battle = True
                fs += battle_loop(m, ver, '%s_%02d_bt' % (name, ti), every=3)
                grab()
                break
    for k in range(4): g.press('b', 6, 20); g.run(30); grab()
    # もどれたか（会話の 窓が のこる・うごけない を 見る）
    back = m.in_ow(ver)
    if back:
        g.run(30); f2 = '%s/_chk_%s_%d.png' % (SH, ver, os.getpid())
        p0 = m.pos(ver)
        d0 = g.r8(V[ver]['obj'] + 0x18)
        g.press('down', 20, 10); g.run(40)
        p1 = m.pos(ver); d1 = g.r8(V[ver]['obj'] + 0x18)
        p1 = (p1, d1); p0 = (p0, d0)
        # ふだんは 向きが かわるか 1 マス うごく。スクリプトが 動いたまま なら 位置も 向きも かわらない
        rec['moved'] = p0 != p1
    else:
        for k in range(10): g.press('b', 6, 20); g.run(60); grab()
        back = m.in_ow(ver)
        rec['late'] = True
    rec['back'] = back; rec['battle'] = battle; rec['cb2'] = '%X' % m.cb2(ver)
    out = []; last = None
    for f in fs:
        h = hsh(f)
        if h != last: out.append(f)
        last = h
    rec['shots'] = out
    logf.write(json.dumps(rec, ensure_ascii=False) + '\n'); logf.flush()
    rows += [[f] for f in out]
    print(ti, kind, lid, tx, ty, len(out), 'texts', len(rec['texts']), 'back', back, flush=True)
for p in range(0, len(rows), 48):
    sheet(rows[p:p + 48], '%s/sw_%s_%s_%d.png' % (SH, name, ver, p // 48), cols=6)
m.close()
print('done', name, flush=True)
