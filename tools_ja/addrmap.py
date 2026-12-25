"""Journey v1.0.1（roms/journey.gba）のアドレス → v1.0.4（roms/journey_v104.gba）のアドレスの対応表を作る。

  python3 -I tools_ja/addrmap.py            → work/addrmap.json
  python3 -I tools_ja/addrmap.py 1568E4 …   → その場所だけ調べて表示する

v1.0.4 は作り直し（decomp の再ビルド）で、ほぼ全部のバイトがちがい、プログラムもデータも
ばらばらの量だけずれている。そこで「同じ中身の場所」をさがす：

  1. tools_ja/*.py の 16 進の定数（0x40000 以上の ROM の場所、0x08/0x09/0x0A つきのポインタ、
     0x02/0x03 の RAM）を集める（ファイル:行・その行）。
  2. 新しい ROM の全部の場所の 12 バイトのハッシュの索引を作り、古い ROM の その場所の まわり
     （±512 バイト）の「ポインタでない」12 バイトを種にして、新しい ROM で同じ所をさがす。
     種ごとの ずれ（新 − 旧）を、場所に近いほど重く数えて、ずれの候補を出す。
  3. 候補のずれごとに、いくつかの窓（±16・±64・±256・前だけ・後だけ）で中身を比べる。
       プログラム：BL の 2 つの半語、ldr rX,[pc] の定数の場所、ポインタらしい 4 バイトそろえの語は比べない
       データ：ポインタらしい 4 バイト（そろっていなくても。スクリプトの中のポインタ）・RAM の語は比べない
     いちばん合う候補が 1 つだけなら決まり。同じくらい合う候補が 2 つ以上なら、まわり（±4KB）の
     ずれ（一つしかない種の ずれ）に合う方をとる。それでも決まらなければ ambiguous。
  4. 見つからないときは、その場所（か その少し前の、ポインタで指されている頭）を指している
     ポインタ（プログラムの定数・表）をさがし、そのポインタの場所を 2〜3 の方法で新しい ROM に移して、
     そこにある新しいポインタを読む（xref）。
  5. 場所が 4 バイトそろえのポインタ（プログラムの定数・表の中）なら、指している先も移して、
     新しい ROM のその場所の値が「先を移したもの」と同じかを確かめる（ptr_ok）。
  6. RAM のアドレスは、古い ROM のプログラムの定数で その値（か近い値）を持つ所を移し、新しい値を読む。

出力（work/addrmap.json）：
  "map": { "0x1568E4": {"new": "0x136F54", "how": "...", "conf": 0.99, "kind": "code", "refs": [...],
                         "same_bytes": n, "check": "..."}, ... }
  "ram": { "0x2003DB8": {...} }, "unmatched": [...], "ambiguous": [...], "notes": [...]
"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import os, re, sys, json, glob, struct, collections, ast
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
OLD = os.path.join(ROOT, 'roms', 'journey.gba')
NEW = os.path.join(ROOT, 'roms', 'journey_v104.gba')
OUT = os.path.join(ROOT, 'work', 'addrmap.json')
CACHE = f'{JJP_SCR}/am'

OLD_CODE_END = 0x30B600        # v1.0.1 のプログラムの終わり（code_end_of で求めた値。romscan.py の CODE_END 0x340000 はゆるい上限）
OLD_USED_END = 0x1F7AAAC       # v1.0.1 の使っている所の終わり（この先は日本語化のあき領域）
K = 12                         # 種の長さ


# ------------------------------------------------------------------ ROM と索引
def _hash_all(d):
    a = np.frombuffer(d, dtype=np.uint8).astype(np.uint64)
    n = len(d) - K + 1
    h = np.zeros(n, dtype=np.uint64)
    P = np.uint64(0x100000001B3)
    with np.errstate(over='ignore'):
        for j in range(K):
            h = h * P + a[j:j + n] + np.uint64(1)
    return h


def _hash_one(b):
    h = 0
    for x in b:
        h = (h * 0x100000001B3 + x + 1) & 0xFFFFFFFFFFFFFFFF
    return h


class Index:
    def __init__(self, d, name):
        os.makedirs(CACHE, exist_ok=True)
        p = os.path.join(CACHE, 'idx_%s_%d.npz' % (name, len(d)))
        if os.path.exists(p):
            z = np.load(p)
            self.h, self.pos = z['h'], z['pos']
        else:
            h = _hash_all(d)
            order = np.argsort(h, kind='stable').astype(np.uint32)
            self.h, self.pos = h[order], order
            np.savez(p, h=self.h, pos=self.pos)

    def find(self, b, cap=64):
        x = np.uint64(_hash_one(b))
        i = int(np.searchsorted(self.h, x, 'left'))
        j = int(np.searchsorted(self.h, x, 'right'))
        if j - i > cap:
            return None
        return self.pos[i:j].tolist()


def is_romptr(v):
    return 0x08000000 <= v < 0x0A000000


# ------------------------------------------------------------------ 比べない所
def mask_data(d, a, b):
    """a〜b のうち比べる所（True）。ポインタらしい 4 バイト（そろっていなくても）と RAM の語は外す"""
    n = b - a
    m = np.ones(n, dtype=bool)
    lo, hi = max(0, a - 3), min(len(d), b + 3)
    seg = d[lo:hi]
    for i in range(len(seg) - 3):
        top = seg[i + 3]
        if top in (0x08, 0x09) or (top in (0x02, 0x03) and (lo + i) % 4 == 0 and seg[i + 2] < 0x08) \
                or (top in (0x0A,) and (lo + i) % 4 == 0):
            s = lo + i - a
            m[max(0, s):max(0, min(n, s + 4))] = False
    return m


def mask_code(d, a, b):
    """プログラム：BL の組・ldr rX,[pc] の定数・ポインタらしいそろった語を外す"""
    n = b - a
    m = np.ones(n, dtype=bool)
    a2 = a & ~1
    for o in range(a2, b, 2):
        if o + 2 > len(d):
            break
        h = d[o] | d[o + 1] << 8
        if 0xF000 <= h < 0xF800 and o + 4 <= len(d):
            h2 = d[o + 2] | d[o + 3] << 8
            if h2 >= 0xF800:
                m[max(0, o - a):max(0, min(n, o + 4 - a))] = False
        elif h & 0xF800 == 0x4800:
            t = ((o + 4) & ~3) + (h & 0xFF) * 4
            if a - 4 < t < b:
                m[max(0, t - a):max(0, min(n, t + 4 - a))] = False
    for o in range((a + 3) & ~3, b - 3, 4):
        top = d[o + 3]
        if top in (0x08, 0x09, 0x0A) or (top in (0x02, 0x03) and d[o + 2] < 0x08):
            m[o - a:o - a + 4] = False
    return m


class Matcher:
    def __init__(self):
        self.d0 = open(OLD, 'rb').read()
        self.d1 = open(NEW, 'rb').read()
        self.idx = Index(self.d1, 'new')
        self.u0 = np.frombuffer(self.d0, dtype=np.uint32)
        self.u1 = np.frombuffer(self.d1, dtype=np.uint32)
        self._ctx = {}
        self._memo = {}
        self.new_code_end = None

    # -------------------------------------------------- 種と ずれの候補
    code_end0 = OLD_CODE_END

    def kind_of(self, a):
        return 'code' if a < self.code_end0 else 'data'

    def mask(self, a, b, kind):
        a, b = max(0, a), min(len(self.d0), b)
        return (mask_code if kind == 'code' else mask_data)(self.d0, a, b), a, b

    def seeds(self, a, radius, kind, step=2, unique_only=False):
        """(種の場所, 新しい ROM の場所の一覧)"""
        lo, hi = max(0, a - radius), min(len(self.d0) - K, a + radius)
        m, ma, mb = self.mask(lo, hi + K, kind)
        out = []
        p = lo
        while p < hi:
            seg = m[p - ma:p - ma + K]
            if len(seg) == K and seg.all():
                b = self.d0[p:p + K]
                if len(set(b)) >= 4:
                    hits = self.idx.find(b, cap=1 if unique_only else 48)
                    if hits:
                        out.append((p, hits))
            p += step
        return out

    def context_deltas(self, a, kind):
        """まわり ±4KB の、新しい ROM で一つしかない種の ずれ（多い順）"""
        key = (a >> 8, kind)
        if key in self._ctx:
            return self._ctx[key]
        c = collections.Counter()
        for p, hits in self.seeds(a, 4096, kind, step=32, unique_only=True):
            if len(hits) == 1:
                c[hits[0] - p] += 1
        self._ctx[key] = c
        return c

    # -------------------------------------------------- 比べる
    def score(self, a, delta, lo, hi, kind):
        """a+lo〜a+hi を新しい ROM の a+delta+lo〜 と比べる：(合った数, 比べた数)"""
        s, e = a + lo, a + hi
        s2 = s + delta
        if s < 0 or s2 < 0 or e > len(self.d0) or e + delta > len(self.d1):
            cut0 = max(0 - s, 0 - s2, 0)
            cut1 = max(e - len(self.d0), e + delta - len(self.d1), 0)
            s += cut0
            e -= cut1
            s2 = s + delta
            if e <= s:
                return 0, 0
        m, ma, mb = self.mask(s, e, kind)
        x = np.frombuffer(self.d0[s:e], dtype=np.uint8)
        y = np.frombuffer(self.d1[s2:s2 + (e - s)], dtype=np.uint8)
        eq = (x == y) & m
        return int(eq.sum()), int(m.sum())

    WINDOWS = ((-16, 16), (-64, 64), (0, 16), (0, 64), (0, 256), (-16, 0), (-64, 0), (-256, 0))

    def evaluate(self, a, delta, kind):
        r = {}
        for lo, hi in self.WINDOWS:
            ok, n = self.score(a, delta, lo, hi, kind)
            r['%d:%d' % (lo, hi)] = (ok / n) if n else 0.0
        # 場所からそのまま同じバイトがいくつ続くか（比べない所も中身で）
        n = 0
        while a + n < len(self.d0) and a + delta + n < len(self.d1) and n < 256 \
                and self.d0[a + n] == self.d1[a + delta + n]:
            n += 1
        r['same'] = n
        return r

    @staticmethod
    def overall(ev):
        # 後ろ向き・前向きの よい方（となりの関数・データが変わっていても、その場所の側が合えばよい）
        f = 0.5 * ev['0:16'] + 0.3 * ev['0:64'] + 0.2 * ev['0:256']
        b = 0.5 * ev['-16:0'] + 0.3 * ev['-64:0'] + 0.2 * ev['-256:0']
        return max(f, b, 0.5 * ev['-16:16'] + 0.5 * ev['-64:64'])

    # -------------------------------------------------- 一つの場所
    def core_len(self, a, kind):
        """その場所の「中身そのもの」の長さ（文字列なら FF まで、ほかは 16 バイト）"""
        if kind == 'code':
            return 8
        e = self.d0.find(b'\xff', a, a + 300)
        if describe(self.d0, a) == 'text?' and e > a:
            return e + 1 - a
        return 16

    def core_score(self, a, delta, L, kind):
        ok, n = self.score(a, delta, 0, L, kind)
        if n == 0:
            return 1.0 if self.d0[a:a + L] == self.d1[a + delta:a + delta + L] else 0.0
        return ok / n

    def match(self, a, kind=None, L=None):
        kind = kind or self.kind_of(a)
        if L is None:
            L = self.core_len(a, kind) if 0 <= a < len(self.d0) else 8
        key = (a, kind, L)
        if key in self._memo:
            return self._memo[key]
        if not (0 <= a < len(self.d0)):
            res = {'old': a, 'kind': kind, 'new': None, 'how': 'out of ROM', 'conf': 0.0}
            self._memo[key] = res
            return res
        votes = collections.Counter()
        for radius in (512, 2048):
            for p, hits in self.seeds(a, radius, kind, step=2 if radius == 512 else 8):
                w = 1.0 / (1 + abs(p - a) / 64) / len(hits)
                for h in hits:
                    votes[h - p] += w
            if votes and max(votes.values()) >= 1.0:
                break
        # 中身そのもの（ポインタでない所）を直接さがした候補も足す
        core = self.d0[a:a + L]
        cm = (mask_code if kind == 'code' else mask_data)(self.d0, a, a + L)
        direct = []
        if L >= 3 and cm.all() and len(set(core)) >= 2:
            i = self.d1.find(core)
            while i >= 0 and len(direct) < 64:
                votes[i - a] += 0.01
                direct.append(i - a)
                i = self.d1.find(core, i + 1)
        res = {'old': a, 'kind': kind, 'core': L}
        if not votes:
            res.update(new=None, how='no seeds', conf=0.0)
            self._memo[key] = res
            return res
        cands = []
        todo = votes.most_common(40)
        todo += [(dd, votes[dd]) for dd in direct if dd not in dict(todo)]
        for delta, v in todo:
            cs = self.core_score(a, delta, L, kind)
            if cs < 0.5 and v < 0.5:
                continue
            ev = self.evaluate(a, delta, kind)
            ev['core'] = cs
            cands.append((cs, self.overall(ev), v, delta, ev))
        if not cands:
            res.update(new=None, how='no candidate with matching core', conf=0.0)
            self._memo[key] = res
            return res
        # 中身そのものが めずらしい（新しい ROM で 3 か所まで）なら中身が合うものを先に。
        # そうでなければ 中身 4 割・まわり 6 割
        distinctive = 0 < len(direct) <= 3 and L >= 4
        if distinctive and any(c[0] >= 0.999 for c in cands):
            cands.sort(key=lambda x: (-(x[0] >= 0.999), -x[1], -x[2]))
        else:
            cands.sort(key=lambda x: (-(0.4 * x[0] + 0.6 * x[1]), -x[2]))
        best = cands[0]
        close = [c for c in cands[1:] if abs(c[0] - best[0]) < 0.05 and c[1] >= best[1] - 0.03 and c[3] != best[3]]
        how = '%s-window' % kind
        resolved = ''
        if close:
            ctx = self.context_deltas(a, kind)
            tied = [best] + close
            inctx = [c for c in tied if ctx.get(c[3], 0) > 0]
            if len(inctx) == 1:
                best = inctx[0]
                resolved = ' (同じ中身 %d か所、まわりの ずれで決めた)' % len(tied)
                close = []
            elif ctx:
                top = [d for d, _ in ctx.most_common(3)]
                dist = sorted(((min(abs(c[3] - t) for t in top), c[3], i) for i, c in enumerate(tied)))
                if len(dist) > 1 and dist[0][0] < 4096 and dist[1][0] > 4 * max(dist[0][0], 64):
                    best = tied[dist[0][2]]
                    resolved = ' (同じ中身 %d か所、近いずれで決めた)' % len(tied)
                    close = []
        cs, sc, v, delta, ev = best
        conf = sc if cs >= 0.999 else min(sc, cs) * 0.6
        changed = ''
        if cs < 0.999:
            # 中身は変わったが、前後（中身の外）がよく合う → 場所はここ（中身が変わった）
            o1, n1 = self.score(a, delta, -64, 0, kind)
            o2, n2 = self.score(a, delta, L, L + 64, kind)
            ctx = (o1 + o2) / max(1, n1 + n2)
            ev['ctx'] = round(ctx, 3)
            if ctx >= 0.85:
                conf = 0.55 + 0.25 * cs + 0.1 * (ctx - 0.85) / 0.15
                changed = ' 中身が変わった（前後 %.2f）' % ctx
        if cs >= 0.999 and len(direct) == 1 and direct[0] == delta and L >= 4 and self.d0.count(core) == 1:
            # v1.0.4 は文字列をまとめて置いている（前後がちがう）ので、両方で一つだけなら まわりを見なくてよい
            conf = max(conf, 0.7 + 0.2 * min(L, 16) / 16)
            how_u = ' (中身が両方で一つだけ)'
        else:
            how_u = ''
        if resolved:
            conf *= 0.9
        if close:
            conf *= 0.5
        res.update(new=a + delta, delta=delta, how=how + resolved + how_u + changed + ('' if cs >= 0.999 or changed else ' (中身 %.2f しか合わない)' % cs),
                   conf=round(conf, 3), ev=ev, alts=[hex(a + c[3]) for c in close][:4])
        self._memo[key] = res
        return res

    # -------------------------------------------------- 指しているポインタから
    def _ptr_index(self):
        if not hasattr(self, '_pv'):
            u = self.u0
            sel = np.nonzero((u >= 0x08000000) & (u < 0x0C000000))[0]
            off = (u[sel] - 0x08000000) % 0x02000000
            order = np.argsort(off, kind='stable')
            self._pv, self._ps = off[order], sel[order] * 4
        return self._pv, self._ps

    def refs_to(self, target):
        """古い ROM で target（ROM オフセット。+1 の Thumb も）を指す 4 バイトそろえの語の場所"""
        pv, ps = self._ptr_index()
        i = int(np.searchsorted(pv, target, 'left'))
        j = int(np.searchsorted(pv, target + 2, 'left'))
        return sorted(int(x) for x in ps[i:j])

    def nearest_ref_start(self, a, back):
        """a 以下で a-back 以上の、ポインタで指されている いちばん近い場所"""
        pv, ps = self._ptr_index()
        i = int(np.searchsorted(pv, a + 1, 'right'))
        while i > 0:
            i -= 1
            t = int(pv[i])
            if t < a - back:
                return None
            if t <= a:
                return t & ~1 if (t & 1 and t < OLD_CODE_END) else t
        return None

    def map_slot(self, s):
        """ポインタの入っている 4 バイトの場所 s を移す（プログラムの中なら関数の対応で、ほかはデータの対応で）"""
        if s < self.code_end0 and getattr(self, 'code', None) is not None:
            m = self.match(s, 'code')
            if m.get('new') is not None and m['conf'] >= 0.9 and m['ev'].get('core', 0) >= 0.999:
                return m['new'], m['conf']
            n, how, c = self.code.map_addr(s)
            return n, c
        m = self.match(s, 'data', 16)
        return m.get('new'), m.get('conf', 0)

    def map_target(self, t):
        """ポインタの先 t（古い）→ 新しい場所（関数なら関数の対応、データなら中身で）"""
        if t < self.code_end0:
            C = getattr(self, 'code', None)
            if C is None:
                return None
            f = C.pair.get(t & ~1)
            return f + (t & 1) if f is not None else None
        m = self.match(t)
        return m['new'] if m.get('new') is not None and m['conf'] >= 0.6 else None

    def ptr_slot_search(self, a):
        """a がポインタの入った 4 バイト：指す先を移し、新しい ROM でその値を持つ語の場所から a を出す"""
        if a % 4 or not is_romptr(struct.unpack_from('<I', self.d0, a)[0]):
            return None
        t = struct.unpack_from('<I', self.d0, a)[0] - 0x08000000
        t1 = self.map_target(t)
        if t1 is None:
            return None
        hits = (np.nonzero(self.u1 == 0x08000000 + t1)[0] * 4).tolist()
        if not hits:
            return None
        incode = a < self.code_end0
        hits = [h for h in hits if (h < getattr(self.code, 'ce1', 0)) == incode] or hits
        if len(hits) == 1:
            return hits[0], 'ptr-slot（先 %X→%X を指す語が新しい ROM に 1 つ）' % (t, t1), 0.85
        if incode and getattr(self, 'code', None) is not None:
            s0, _ = self.code.F0.func_of(a)
            f, why, fc = self.code.find_func(s0) if s0 is not None else (None, '', 0)
            if f is not None:
                inf = [h for h in hits if self.code.F1.func_of(h)[0] == f]
                if len(inf) == 1:
                    return inf[0], 'ptr-slot（先 %X→%X、対応する関数 %X の中の定数）' % (t, t1, f), round(0.6 + 0.3 * fc, 3)
            return None
        sc = sorted(((self.overall(self.evaluate(a, h - a, 'data')), h) for h in hits[:64]), reverse=True)
        if len(sc) == 1 or sc[0][0] > sc[1][0] + 0.1:
            return sc[0][1], 'ptr-slot（先 %X→%X を指す語 %d 個から まわりで）' % (t, t1, len(hits)), round(0.5 + 0.4 * sc[0][0], 3)
        return None

    def via_func_ref(self, a, L):
        """文字列：同じ中身が新しい ROM に いくつかあるとき、古い文字列を使う関数に対応する新しい関数が
        指している方をえらぶ"""
        C = getattr(self, 'code', None)
        if C is None:
            return None
        core = self.d0[a:a + L]
        occ = []
        i = self.d1.find(core)
        while i >= 0 and len(occ) < 64:
            occ.append(i)
            i = self.d1.find(core, i + 1)
        if not occ:
            return None
        want = set()
        for r in self.refs_to(a):
            if r < self.code_end0:
                s0, _ = C.F0.func_of(r)
                if s0 is not None:
                    f, why, fc = C.find_func(s0)
                    if f is not None and fc >= 0.4:
                        want.add(f)
        if not want:
            return None
        sc = []
        for o in occ:
            hits = (np.nonzero(self.u1[:C.ce1 // 4] == 0x08000000 + o)[0] * 4).tolist()
            fs = set(C.F1.func_of(h)[0] for h in hits)
            sc.append((len(fs & want), o))
        sc.sort(reverse=True)
        if sc[0][0] > 0 and (len(sc) == 1 or sc[1][0] < sc[0][0]):
            return sc[0][1], 'func-ref（使う関数 %d 個のうち %d 個が新しい ROM でここを指す。同じ中身 %d か所）' % (len(want), sc[0][0], len(occ)), \
                round(min(0.9, 0.6 + 0.15 * sc[0][0]), 3)
        return None

    def via_ptr_anchor(self, a, radius=48):
        """まわりのポインタの語（先を移せるもの）を目印に：新しい ROM でその先を指す語の場所から a を出す"""
        votes = collections.Counter()
        used = []
        for w in range((a - radius) & ~3, a + radius, 4):
            if w < 0 or w + 4 > len(self.d0):
                continue
            v = struct.unpack_from('<I', self.d0, w)[0]
            if not is_romptr(v):
                continue
            t = v - 0x08000000
            t1 = self.map_target(t)
            if t1 is None:
                continue
            hits = (np.nonzero(self.u1 == 0x08000000 + t1)[0] * 4).tolist()
            if not hits or len(hits) > 64:
                continue
            for h in hits:
                votes[h - (w - a)] += 1.0 / len(hits)
            used.append('%X(→%X)' % (w, t1))
            if len(used) >= 6:
                break
        if not votes:
            return None
        best = votes.most_common(3)
        return best, used

    def via_xref(self, a, back=0x400):
        """a か、a の少し前の頭を指すポインタを新しい ROM へ移して読む"""
        cands = collections.Counter()
        detail = []
        tried = 0
        hi = a
        while tried < 4:
            start = self.nearest_ref_start(hi, hi - max(0, a - back))
            if start is None:
                break
            hi = start - 1
            tried += 1
            refs = [x for x in self.refs_to(start) if (self.u0[x // 4] - 0x08000000) % 0x02000000 in (start, start + 1)]
            if not refs:
                continue
            for s in refs[:24]:
                ns, sconf = self.map_slot(s)
                if ns is None or sconf < 0.55:
                    continue
                if ns % 4:
                    continue
                v = struct.unpack_from('<I', self.d1, ns)[0]
                if not (0x08000000 <= v < 0x0C000000):
                    continue
                if v == self.u0[s // 4] and ns != s:
                    continue          # 古い値のまま（たまたま同じ値の別のもの）
                newstart = (v - 0x08000000) % 0x02000000
                if start < self.code_end0 and v & 1:
                    newstart &= ~1
                cands[newstart + (a - start)] += 1
                detail.append('%X→%X' % (s, ns))
            if cands:
                break
        if not cands:
            return None
        (best, n), = cands.most_common(1)
        tot = sum(cands.values())
        return best, n, tot, start, detail[:6]



# ------------------------------------------------------------------ プログラム（関数ごとの対応）
# v1.0.4 はコンパイラ（の設定）が変わっていて、プログラムの 16 バイトがそのまま残っている所は 1 割ほど。
# そこで「関数」を単位に対応をとる：
#   1. 関数の頭 ＝ BL の飛び先 ＋ ROM の中の Thumb のポインタ（奇数）の先
#   2. 対応の種：データの表の中の関数のポインタ（表の場所をデータの対応で移し、新しい値を読む）・
#      関数の定数（ldr rX,=…）の中の データのポインタ（データの対応で移したもの）が同じ関数
#   3. 対応した関数どうしの命令の並び（レジスタを無視した字句）を合わせて、BL の飛び先・関数のポインタを
#      新しい対応にする（くり返す）
#   4. 場所は、関数の中の命令の並びを合わせて（difflib）同じ命令の所を出す
import difflib


def code_end_of(d):
    h = np.frombuffer(d[:0x400000], dtype=np.uint16)
    isbl = ((h[:-1] & 0xF800) == 0xF000) & ((h[1:] & 0xF800) == 0xF800)
    blk = np.add.reduceat(isbl.astype(int), np.arange(0, len(isbl), 0x80))
    i = 0x200000 // 0x100
    while not all(c < 2 for c in blk[i:i + 64]):
        i += 1
    return i * 0x100


def bl_target(d, o):
    h, l = d[o] | d[o + 1] << 8, d[o + 2] | d[o + 3] << 8
    if h & 0xF800 != 0xF000 or l & 0xF800 != 0xF800:
        return None
    off = ((h & 0x7FF) << 12) | ((l & 0x7FF) << 1)
    if off & 0x400000:
        off -= 0x800000
    return o + 4 + off


class Funcs:
    """一つの ROM の関数の頭と、関数ごとの字句"""
    def __init__(self, d, code_end):
        self.d, self.end = d, code_end
        h = np.frombuffer(d[:code_end + 4], dtype=np.uint16).astype(np.int64)
        hi, lo = h[:-1], h[1:]
        sel = np.nonzero(((hi & 0xF800) == 0xF000) & ((lo & 0xF800) == 0xF800))[0]
        off = ((hi[sel] & 0x7FF) << 12) | ((lo[sel] & 0x7FF) << 1)
        off = np.where(off & 0x400000, off - 0x800000, off)
        tgt = sel * 2 + 4 + off
        starts = set(int(t) for t in tgt if 0 <= t < code_end)
        u = np.frombuffer(d[:len(d) // 4 * 4], dtype=np.uint32)
        th = u[((u & 1) == 1) & (u >= 0x08000001) & (u < 0x08000000 + code_end)].astype(np.int64) - 0x08000001
        starts |= set(int(t) for t in th)
        # ldr の定数で読まれている所（関数の中の定数の場所）は頭にしない
        self.starts = np.array(sorted(starts), dtype=np.int64)
        self._tok = {}

    def func_of(self, a):
        i = int(np.searchsorted(self.starts, a, 'right')) - 1
        if i < 0:
            return None, None
        s = int(self.starts[i])
        e = int(self.starts[i + 1]) if i + 1 < len(self.starts) else self.end
        return s, min(e, s + 0x4000)

    def end_of(self, s):
        i = int(np.searchsorted(self.starts, s, 'right'))
        e = int(self.starts[i]) if i < len(self.starts) else self.end
        return min(e, s + 0x4000)

    def insns(self, s, e):
        """[(場所, 種類, 値)]。種類：'i'（ふつう：値は字句）、'bl'（値は飛び先）、'lit'（値は定数）"""
        key = (s, e)
        if key in self._tok:
            return self._tok[key]
        d = self.d
        out = []
        lits = set()
        o = s
        while o + 2 <= e:
            if o in lits or (o - 2) in lits:
                o += 2
                continue
            h = d[o] | d[o + 1] << 8
            t = h >> 11
            if t == 0x1E and o + 4 <= e and bl_target(d, o) is not None:
                out.append((o, 'bl', bl_target(d, o)))
                o += 4
                continue
            if h & 0xF800 == 0x4800:
                la = ((o + 4) & ~3) + (h & 0xFF) * 4
                if la + 4 <= len(d):
                    if la < e:
                        lits.add(la)
                    out.append((o, 'lit', struct.unpack_from('<I', d, la)[0]))
                o += 2
                continue
            out.append((o, 'i', tok1(h)))
            o += 2
        self._tok[key] = out
        return out


def tok1(h):
    t = h >> 13
    if h < 0x1800:
        op, imm = (h >> 11) & 3, (h >> 6) & 31
        return 'MOV' if op == 0 and imm == 0 else 'S%d#%d' % (op, imm)
    if h < 0x2000:
        i, op, imm = (h >> 10) & 1, (h >> 9) & 1, (h >> 6) & 7
        if i and imm == 0:
            return 'MOV'
        return 'AS%d#%d' % (op, imm) if i else 'AS%dR' % op
    if h < 0x4000:
        return 'I%d#%d' % ((h >> 11) & 3, h & 0xFF)
    if h < 0x4400:
        return 'A%d' % ((h >> 6) & 15)
    if h < 0x4800:
        op = (h >> 8) & 3
        return {0: 'HADD', 1: 'HCMP', 2: 'MOV', 3: 'BX'}[op]
    if h < 0x6000:
        return 'R%d' % ((h >> 9) & 7)
    if h < 0x8000:
        return 'M%d#%d' % ((h >> 11) & 3, (h >> 6) & 31)
    if h < 0x9000:
        return 'HW%d#%d' % ((h >> 11) & 1, (h >> 6) & 31)
    if h < 0xA000:
        return 'SP%d#%d' % ((h >> 11) & 1, h & 0xFF)
    if h < 0xB000:
        return 'ADR%d#%d' % ((h >> 11) & 1, h & 0xFF)
    if h & 0xFF00 == 0xB000:
        return 'SPADJ%d' % (h & 0xFF)
    if h & 0xF600 == 0xB400:
        return 'PUSH' if not h & 0x800 else 'POP'
    if h < 0xD000:
        return 'BX?%X' % (h >> 8)
    if h < 0xE000:
        return 'BC%d' % ((h >> 8) & 15)
    if h < 0xE800:
        return 'B'
    return 'X%X' % (h >> 11)


class CodeMap:
    def __init__(self, M):
        self.M = M
        self.ce0, self.ce1 = code_end_of(M.d0), code_end_of(M.d1)
        self.F0, self.F1 = Funcs(M.d0, self.ce0), Funcs(M.d1, self.ce1)
        self.pair = {}          # 古い関数の頭 → 新しい関数の頭
        self.how = {}
        self._dm = {}
        self.anchors()
        self.build()

    # ---- データの対応（全体の目印）
    def anchors(self):
        M = self.M
        p = os.path.join(CACHE, 'anchors.npz')
        if os.path.exists(p):
            z = np.load(p)
            self.ap, self.aq = z['p'], z['q']
            return
        idx0 = Index(M.d0, 'old')
        h0 = _hash_all(M.d0)
        samp = np.arange(self.ce0, len(M.d0) - K, 8)
        hs = h0[samp]
        del h0
        c1 = np.searchsorted(M.idx.h, hs, 'right') - np.searchsorted(M.idx.h, hs, 'left')
        c0 = np.searchsorted(idx0.h, hs, 'right') - np.searchsorted(idx0.h, hs, 'left')
        ok = (c1 == 1) & (c0 == 1)
        sp = samp[ok]
        q = M.idx.pos[np.searchsorted(M.idx.h, hs[ok], 'left')].astype(np.int64)
        dl = q - sp
        # となりの目印と同じ ずれ のものだけ
        good = np.zeros(len(sp), dtype=bool)
        good[1:] |= dl[1:] == dl[:-1]
        good[:-1] |= dl[:-1] == dl[1:]
        self.ap, self.aq = sp[good], q[good]
        np.savez(p, p=self.ap, q=self.aq)

    def map_data(self, t):
        """データの場所 t（古い）→ 新しい場所（まわりの目印の ずれ。前後の目印の ずれ が同じときだけ）"""
        if t in self._dm:
            return self._dm[t]
        i = int(np.searchsorted(self.ap, t, 'right'))
        r = None
        if 0 < i < len(self.ap):
            pl, pr = int(self.ap[i - 1]), int(self.ap[i])
            dl, dr = int(self.aq[i - 1]) - pl, int(self.aq[i]) - pr
            if dl == dr and pr - pl < 0x4000:
                r = t + dl
            elif t - pl < 64 and self.M.d0[pl:t + 1] == self.M.d1[pl + dl:t + dl + 1]:
                r = t + dl
            elif pr - t < 64 and self.M.d0[t:pr] == self.M.d1[t + dr:pr + dr]:
                r = t + dr
        self._dm[t] = r
        return r

    # ---- 関数の字句（新しい側の名前にそろえる）
    def norm_lit(self, v, side):
        if 0x08000000 <= v < 0x0A000000:
            o = v - 0x08000000
            ce = self.ce0 if side == 0 else self.ce1
            if o < ce:
                if side == 0:
                    n = self.pair.get(o & ~1)
                    return 'F%X' % n if n is not None else 'F?'
                return 'F%X' % (o & ~1)
            if side == 0:
                n = self.map_data(o)
                return 'D%X' % n if n is not None else 'D?'
            return 'D%X' % o
        if 0x02000000 <= v < 0x04000000:
            return 'RAM'
        return 'K%X' % v

    def toks(self, side, s, e):
        F = self.F0 if side == 0 else self.F1
        out = []
        for o, k, v in F.insns(s, e):
            if k == 'bl':
                if side == 0:
                    n = self.pair.get(v)
                    out.append('BL%X' % n if n is not None else 'BL?')
                else:
                    out.append('BL%X' % v)
            elif k == 'lit':
                out.append('L' + self.norm_lit(v, side))
            else:
                out.append(v)
        return out

    def similar(self, s0, s1):
        """字句の形（レジスタ・飛び先・定数の値を無視）で比べる"""
        e0, e1 = self.F0.end_of(s0), self.F1.end_of(s1)
        i0, i1 = self.F0.insns(s0, e0), self.F1.insns(s1, e1)
        a = [self._shape(x) for x in i0]
        b = [self._shape(x) for x in i1]
        sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
        return sm.ratio(), sm, i0, i1

    def build(self):
        M = self.M
        p = os.path.join(CACHE, 'funcpairs.json')
        if os.path.exists(p):
            z = json.load(open(p))
            self.pair = {int(k): v for k, v in z['pair'].items()}
            self.how = {int(k): v for k, v in z['how'].items()}
            self.votes = {int(k): collections.Counter({int(a): b for a, b in v}) for k, v in z['votes'].items()}
            return
        votes = collections.defaultdict(collections.Counter)
        # 1. データの表の中の関数のポインタ
        u0 = M.u0
        sel = np.nonzero(((u0 & 1) == 1) & (u0 >= 0x08000001) & (u0 < 0x08000000 + self.ce0))[0]
        for i in sel.tolist():
            slot = i * 4
            if slot < self.ce0 + 0x100:
                continue
            ns = self.map_data(slot)
            if ns is None or ns % 4:
                continue
            v = struct.unpack_from('<I', M.d1, ns)[0]
            if v & 1 and 0x08000001 <= v < 0x08000000 + self.ce1:
                votes[int(u0[i]) - 0x08000001][v - 0x08000001] += 3
        # 2. 関数の定数の中のデータのポインタ（同じ組を持つ関数）
        inv = collections.defaultdict(set)
        sigs1 = {}
        for s in self.F1.starts.tolist():
            e = self.F1.end_of(s)
            sg = set()
            for o, k, v in self.F1.insns(s, e):
                if k == 'lit' and 0x08000000 + self.ce1 <= v < 0x0A000000:
                    sg.add(v - 0x08000000)
            sigs1[s] = sg
            for x in sg:
                inv[x].add(s)
        for s in self.F0.starts.tolist():
            e = self.F0.end_of(s)
            c = collections.Counter()
            for o, k, v in self.F0.insns(s, e):
                if k == 'lit' and 0x08000000 + self.ce0 <= v < 0x0A000000:
                    n = self.map_data(v - 0x08000000)
                    if n is not None and n in inv and len(inv[n]) <= 8:
                        for f in inv[n]:
                            c[f] += 1.0 / len(inv[n])
            for f, w in c.items():
                votes[s][f] += w
        # 3. そのまま残っている 12 バイト（両方で一つしかないもの）
        idx0 = Index(M.d0, 'old')
        h0 = _hash_all(M.d0[:self.ce0 + K])
        samp = np.arange(0, self.ce0, 16)
        hs = h0[samp]
        c1 = np.searchsorted(M.idx.h, hs, 'right') - np.searchsorted(M.idx.h, hs, 'left')
        c0 = np.searchsorted(idx0.h, hs, 'right') - np.searchsorted(idx0.h, hs, 'left')
        ok = np.nonzero((c1 == 1) & (c0 == 1))[0]
        for i in ok.tolist():
            p0 = int(samp[i])
            b = M.d0[p0:p0 + K]
            if len(set(b)) < 5 or not mask_code(M.d0, p0, p0 + K).all():
                continue
            q = int(M.idx.pos[np.searchsorted(M.idx.h, hs[i], 'left')])
            if q >= self.ce1:
                continue
            s0, _ = self.F0.func_of(p0)
            s1, _ = self.F1.func_of(q)
            if s0 is not None and s1 is not None and abs((p0 - s0) - (q - s1)) < 0x200:
                votes[s0][s1] += 1
        # 種を決める（よく合うものだけ）
        base = votes
        ratio_memo = {}

        def ratio(s0, g):
            k = (s0, g)
            if k not in ratio_memo:
                ratio_memo[k] = self.similar(s0, g)[0]
            return ratio_memo[k]

        def settle(V):
            """票と字句の似かたから、1 対 1 の対応を作りなおす（票の強いものから）"""
            pair, how, used = {}, {}, set()
            for s0, c in sorted(V.items(), key=lambda kv: -max(kv[1].values(), default=0)):
                best = [(g, w) for g, w in c.most_common(8) if g not in used][:6]
                if not best:
                    continue
                n0 = len(self.F0.insns(s0, self.F0.end_of(s0)))
                sc = []
                for g, w in best:
                    r = ratio(s0, g)
                    sc.append((r * (1 + 0.15 * min(w, 4)), r, w, g))
                sc.sort(reverse=True)
                top, r, w, f = sc[0]
                margin = len(sc) == 1 or sc[1][0] < top * 0.85
                if w < 2:
                    ok = margin and (r >= 0.9 or (r >= 0.6 and n0 >= 12))
                else:
                    ok = (r >= 0.45 and margin) or (r >= 0.3 and margin) \
                        or (w >= 4 and r >= 0.15 and margin and (len(sc) == 1 or sc[1][2] <= w * 0.5))
                if ok:
                    pair[s0] = f
                    used.add(f)
                    how[s0] = 'votes %.1f ratio %.2f%s' % (w, r, '' if len(sc) == 1 else ' (次 %.2f)' % sc[1][1])
            return pair, how

        self.pair, self.how = settle(base)
        # 3. 対応した関数の中の BL・関数のポインタを合わせて広げる（毎回 対応を作りなおす）
        for it in range(15):
            newv = collections.defaultdict(collections.Counter)
            for s0, f in list(self.pair.items()):
                e0, e1 = self.F0.end_of(s0), self.F1.end_of(f)
                i0, i1 = self.F0.insns(s0, e0), self.F1.insns(f, e1)
                a = [self._shape(x) for x in i0]
                b = [self._shape(x) for x in i1]
                sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
                for tag, a0, a1, b0, b1 in sm.get_opcodes():
                    if tag == 'equal' or (tag == 'replace' and a1 - a0 == b1 - b0):
                        for x, y in zip(i0[a0:a1], i1[b0:b1]):
                            if x[1] == 'bl' and y[1] == 'bl':
                                newv[x[2]][y[2]] += 1
                            elif x[1] == 'lit' and y[1] == 'lit' and x[2] & 1 and y[2] & 1 \
                                    and 0x08000001 <= x[2] < 0x08000000 + self.ce0 and 0x08000001 <= y[2] < 0x08000000 + self.ce1:
                                newv[x[2] - 0x08000001][y[2] - 0x08000001] += 1
                # 呼び出しの並び：前後の対応ずみの呼び出しの間の数が同じなら、順に組にする
                for kind in ('bl', 'fp'):
                    if kind == 'bl':
                        x0 = [x[2] for x in i0 if x[1] == 'bl']
                        x1 = [y[2] for y in i1 if y[1] == 'bl']
                    else:
                        x0 = [x[2] - 0x08000001 for x in i0 if x[1] == 'lit' and x[2] & 1 and 0x08000001 <= x[2] < 0x08000000 + self.ce0]
                        x1 = [y[2] - 0x08000001 for y in i1 if y[1] == 'lit' and y[2] & 1 and 0x08000001 <= y[2] < 0x08000000 + self.ce1]
                    if not x0 or not x1:
                        continue
                    k0 = [self.pair.get(t, 'U') for t in x0]
                    sm2 = difflib.SequenceMatcher(None, k0, x1, autojunk=False)
                    for tag, a0, a1, b0, b1 in sm2.get_opcodes():
                        if tag == 'replace' and a1 - a0 == b1 - b0:
                            for t0, t1 in zip(x0[a0:a1], x1[b0:b1]):
                                newv[t0][t1] += 1
                    if len(x0) == len(x1):
                        for t0, t1 in zip(x0, x1):
                            newv[t0][t1] += 0.5
            V = collections.defaultdict(collections.Counter)
            for src in (base, newv):
                for k, c in src.items():
                    V[k].update(c)
            for k, f in self.pair.items():      # 今の対応は少し強く（行ったり来たりしないように）
                V[k][f] += 2
            pair, how = settle(V)
            diff = sum(1 for k in set(pair) | set(self.pair) if pair.get(k) != self.pair.get(k))
            self.pair, self.how = pair, how
            votes = V
            print('  関数の対応 くり返し %d: %d（変わった %d）' % (it, len(pair), diff), file=sys.stderr)
            if diff == 0:
                break
        self.votes = votes
        json.dump({'pair': {str(k): v for k, v in self.pair.items()}, 'how': {str(k): v for k, v in self.how.items()},
                   'votes': {str(k): c.most_common(8) for k, c in votes.items()}},
                  open(p, 'w'))

    @staticmethod
    def _shape(x):
        o, k, v = x
        if k == 'bl':
            return 'BL'
        if k == 'lit':
            return 'L'
        return v

    def chain(self):
        """対応の中で、古い順と新しい順がそろっているもの（最長増加列）"""
        if hasattr(self, '_chain'):
            return self._chain
        ps = sorted(self.pair.items())
        import bisect
        tails, tidx, prev = [], [], [-1] * len(ps)
        for i, (o, n) in enumerate(ps):
            j = bisect.bisect_left(tails, n)
            if j == len(tails):
                tails.append(n)
                tidx.append(i)
            else:
                tails[j] = n
                tidx[j] = i
            prev[i] = tidx[j - 1] if j else -1
        out = []
        k = tidx[-1] if tidx else -1
        while k >= 0:
            out.append(ps[k])
            k = prev[k]
        out.reverse()
        self._chain = (np.array([x[0] for x in out]), np.array([x[1] for x in out]))
        return self._chain

    def dataref_search(self, s):
        """関数 s の定数のデータのポインタを（中身で）移し、それを定数に持つ新しい関数から いちばん似たもの"""
        e = self.F0.end_of(s)
        c = collections.Counter()
        n = 0
        for o, k, v in self.F0.insns(s, e):
            if k == 'lit' and 0x08000000 + self.ce0 <= v < 0x0A000000:
                t1 = self.M.map_target((v - 0x08000000) % 0x02000000)
                if t1 is None:
                    continue
                n += 1
                hits = np.nonzero((self.M.u1[:self.ce1 // 4] == 0x08000000 + t1) | (self.M.u1[:self.ce1 // 4] == 0x09000000 + t1 - 0x01000000))[0]
                fs = set(self.F1.func_of(int(h) * 4)[0] for h in hits)
                for g in fs:
                    if g is not None:
                        c[g] += 1.0 / len(fs)
        if not c:
            return None, 0, 'データの定数なし（%d）' % n
        sc = sorted(((self.similar(s, g)[0] + 0.1 * min(w, 3), self.similar(s, g)[0], w, g) for g, w in c.most_common(6)), reverse=True)
        top = sc[0]
        return top[3], top[1], 'データの定数 %d 個から %d 関数、ratio %.2f 票 %.1f%s' % (
            n, len(c), top[1], top[2], '' if len(sc) == 1 else '（次 %.2f）' % sc[1][1])

    def interval_search(self, s):
        """まだ対応のない関数 s：前後の（順のそろった）対応の間にある新しい関数から、いちばん似たもの"""
        co, cn = self.chain()
        i = int(np.searchsorted(co, s))
        lo = int(cn[i - 1]) if i > 0 else 0
        hi = int(cn[i]) if i < len(cn) else self.ce1
        if co[i - 1] == s if i > 0 else False:
            return int(cn[i - 1]), 1.0, 'chain'
        j0 = int(np.searchsorted(self.F1.starts, lo))
        j1 = int(np.searchsorted(self.F1.starts, hi))
        cands = self.F1.starts[j0:j1 + 1].tolist()
        if len(cands) > 400:
            # 遠すぎる：古い場所の割合で近いあたりだけ
            olo = int(co[i - 1]) if i > 0 else 0
            ohi = int(co[i]) if i < len(co) else self.ce0
            guess = lo + (hi - lo) * (s - olo) / max(1, ohi - olo)
            cands = sorted(cands, key=lambda g: abs(g - guess))[:400]
        vs = self.votes.get(s, {})
        sc = []
        for g in cands:
            r = self.similar(s, g)[0]
            sc.append((r + 0.05 * min(vs.get(g, 0), 4), r, g))
        sc.sort(reverse=True)
        if not sc:
            return None, 0, 'no candidates'
        top = sc[0]
        nxt = sc[1][1] if len(sc) > 1 else 0
        return top[2], top[1], 'interval %X-%X の %d 関数から ratio %.2f（次 %.2f）' % (lo, hi, len(cands), top[1], nxt)

    def feat(self, side, s0):
        """関数の特徴（字句の多重集合。BL・定数は新しい側の名前で）"""
        F = self.F0 if side == 0 else self.F1
        e = F.end_of(s0)
        c = collections.Counter()
        for o, k, v in F.insns(s0, e):
            if k == 'bl':
                if side == 0:
                    n = self.pair.get(v)
                    c['BL%X' % n if n is not None else 'BL?%X' % v] += 1
                else:
                    c['BL%X' % v] += 1
            elif k == 'lit':
                if side == 0 and 0x08000000 + self.ce0 <= v < 0x0A000000:
                    t1 = self.M.map_target((v - 0x08000000) % 0x02000000)
                    c['LD%X' % t1 if t1 is not None else 'LD?%X' % v] += 1
                elif 0x08000000 <= v < 0x0A000000:
                    c['L' + self.norm_lit(v, side)] += 1
                elif 0x02000000 <= v < 0x04000000:
                    c['RAM'] += 1
                else:
                    c['K%X' % v] += 1
            elif v not in ('MOV', 'PUSH', 'POP', 'BX', 'B'):
                c[v] += 1
        return c

    def fsim(self, s0, g):
        a, b = self.feat(0, s0), self.feat(1, g)
        inter = sum((a & b).values())
        uni = sum((a | b).values())
        return inter / uni if uni else 0.0

    def score_pair(self, s0, g):
        return 0.5 * self.similar(s0, g)[0] + 0.5 * self.fsim(s0, g)

    def best_of(self, s0, cands, votes=None):
        sc = []
        for g in cands:
            r = self.similar(s0, g)[0]
            fs = self.fsim(s0, g)
            sc.append((0.5 * r + 0.5 * fs + 0.05 * min((votes or {}).get(g, 0), 3), r, fs, g))
        sc.sort(reverse=True)
        return sc

    def find_func(self, s0):
        """古い関数 s0 → (新しい関数, 説明, 信頼度)"""
        if s0 in self.pair:
            f = self.pair[s0]
            r, fs = self.similar(s0, f)[0], self.fsim(s0, f)
            # 対応はあるが特徴が合わないときは、ほかの候補とくらべる
            if 0.5 * r + 0.5 * fs >= 0.45:
                return f, '対応 %s; 似かた %.2f 特徴 %.2f' % (self.how.get(s0, ''), r, fs), min(1.0, 0.45 + 0.5 * r + 0.3 * fs)
        cands = set()
        if s0 in self.pair:
            cands.add(self.pair[s0])
        cands |= set(self.votes.get(s0, {}).keys())
        e = self.F0.end_of(s0)
        nd = 0
        for o, k, v in self.F0.insns(s0, e):
            if k == 'lit' and 0x08000000 + self.ce0 <= v < 0x0A000000:
                t1 = self.M.map_target((v - 0x08000000) % 0x02000000)
                if t1 is None:
                    continue
                nd += 1
                hits = np.nonzero(self.M.u1[:self.ce1 // 4] == 0x08000000 + t1)[0]
                fs = set(self.F1.func_of(int(h) * 4)[0] for h in hits[:64])
                if len(fs) <= 40:
                    cands |= {g for g in fs if g is not None}
            elif k == 'bl':
                pass
        # 呼び出し元：古い関数を呼んでいる対応ずみの関数の中で、同じ並びの BL の先
        # 前後の（順のそろった）対応の間
        co, cn = self.chain()
        i = int(np.searchsorted(co, s0))
        lo = int(cn[i - 1]) if i > 0 else 0
        hi = int(cn[i]) if i < len(cn) else self.ce1
        j0, j1 = int(np.searchsorted(self.F1.starts, lo)), int(np.searchsorted(self.F1.starts, hi))
        if j1 - j0 <= 200:
            cands |= set(self.F1.starts[j0:j1 + 1].tolist())
        if not cands:
            return None, '候補なし', 0.0
        sc = self.best_of(s0, cands, self.votes.get(s0))
        top, r, fs, g = sc[0]
        nxt = sc[1][0] if len(sc) > 1 else 0.0
        why = '候補 %d から 似かた %.2f 特徴 %.2f（次の点 %.2f / 1位 %.2f）' % (len(sc), r, fs, nxt, top)
        if top < 0.3:
            return None, why, 0.0
        conf = min(0.9, 0.3 + top) * (1.0 if top - nxt >= 0.1 else 0.7)
        return g, why, round(conf, 3)

    def locate(self, s0, f, a):
        """関数 s0（古い）の中の場所 a → 関数 f（新しい）の中の同じ命令"""
        e0, e1 = self.F0.end_of(s0), self.F1.end_of(f)
        i0, i1 = self.F0.insns(s0, e0), self.F1.insns(f, e1)
        t0 = [self._ftok(0, x) for x in i0]
        t1 = [self._ftok(1, y) for y in i1]
        k, slot_off = None, None
        for j, x in enumerate(i0):
            ln = 4 if x[1] == 'bl' else 2
            if x[0] <= a < x[0] + ln:
                k = j
                break
        if k is None:
            for j, x in enumerate(i0):
                if x[1] == 'lit':
                    h = self.M.d0[x[0]] | self.M.d0[x[0] + 1] << 8
                    la = ((x[0] + 4) & ~3) + (h & 0xFF) * 4
                    if la <= a < la + 4:
                        k, slot_off = j, a - la
                        break
        if k is None:
            return None, 'not an insn', 0.0
        sm = difflib.SequenceMatcher(None, t0, t1, autojunk=False)
        al = self._align(sm, k)
        # 同じ字句の命令をさがし、前後 4 命令の字句がよく合うものをえらぶ
        want = t0[k]
        cands = [j for j, t in enumerate(t1) if t == want]
        if not cands and want.startswith(('BL?', 'LD?')):
            cands = [j for j, t in enumerate(t1) if t[:2] == want[:2]]

        def ctx(j):
            sc = 0
            for d in range(-4, 5):
                if d == 0:
                    continue
                if 0 <= k + d < len(t0) and 0 <= j + d < len(t1) and t0[k + d] == t1[j + d]:
                    sc += 1.0 / abs(d)
            return sc
        how = ''
        best = None
        if cands:
            rank = sorted(((ctx(j) + (0.5 if al and al[0] == j else 0) - 0.002 * abs(j - (al[0] if al else j)), j) for j in cands), reverse=True)
            if len(rank) == 1 or rank[0][0] > rank[1][0] + 0.3:
                best = rank[0][1]
                c = 0.9 if (al and al[0] == best) or len(cands) == 1 else 0.75
                how = '同じ命令（%s）%d 個から' % (want, len(cands))
            elif al and any(j == al[0] for _, j in rank[:2]):
                best = al[0]
                c = 0.6
                how = '同じ命令（%s）%d 個、並びで' % (want, len(cands))
        if best is None and al is not None:
            best = al[0]
            c = {'equal': 0.8, 'replace': 0.55, 'approx': 0.35}[al[1]]
            how = '並び（%s）' % al[1]
        if best is None:
            # 近くの合った命令からの数で（同じ命令はない：中身が変わった）
            for d in range(1, 12):
                for kk in (k - d, k + d):
                    if 0 <= kk < len(t0):
                        aa = self._align(sm, kk)
                        if aa and aa[1] == 'equal':
                            jj = aa[0] + (k - kk)
                            if 0 <= jj < len(i1):
                                best = jj
                                break
                if best is not None:
                    break
            if best is None:
                return None, '命令 %X（%s）が新しい関数にない' % (i0[k][0], want), 0.0
            c = 0.3
            how = '同じ命令（%s）なし。近くの合った命令から %d 個目（中身が変わっている。手で確かめる）' % (want, d)
        y = i1[best]
        if slot_off is not None:
            if y[1] != 'lit':
                return None, '定数の場所：新しい命令が ldr でない', 0.0
            h1 = self.M.d1[y[0]] | self.M.d1[y[0] + 1] << 8
            la1 = ((y[0] + 4) & ~3) + (h1 & 0xFF) * 4
            return la1 + slot_off, 'ldr %X→%X の定数の場所; %s' % (i0[k][0], y[0], how), c
        return y[0] + (a - i0[k][0]), how, c

    def _ftok(self, side, x):
        o, k, v = x
        if k == 'bl':
            if side == 0:
                n = self.pair.get(v)
                return 'BL%X' % n if n is not None else 'BL?'
            return 'BL%X' % v
        if k == 'lit':
            if side == 0 and 0x08000000 + self.ce0 <= v < 0x0A000000:
                t1 = self.M.map_target((v - 0x08000000) % 0x02000000)
                return 'LD%X' % t1 if t1 is not None else 'LD?'
            if 0x08000000 <= v < 0x0A000000:
                return 'L' + self.norm_lit(v, side)
            if 0x02000000 <= v < 0x04000000:
                return 'RAM'
            return 'K%X' % v
        return v

    def map_addr(self, a):
        """関数の中の場所 a → (新しい場所, 説明, 信頼度)"""
        s0, e = self.F0.func_of(a)
        if s0 is None:
            return None, 'no function', 0.0
        f, why, fc = self.find_func(s0)
        if f is None:
            return None, '関数 %X の対応なし（%s）' % (s0, why), 0.0
        n, how, c = self.locate(s0, f, a)
        if n is None:
            return None, '関数 %X→%X（%s）: %s' % (s0, f, why, how), 0.0
        return n, '関数 %X→%X（%s）; %s' % (s0, f, why, how), round(fc * c, 3)

    @staticmethod
    def _align(sm, k):
        for tag, a0, a1, b0, b1 in sm.get_opcodes():
            if a0 <= k < a1:
                if tag == 'equal':
                    return b0 + (k - a0), 'equal'
                if tag == 'replace':
                    if a1 - a0 == b1 - b0:
                        return b0 + (k - a0), 'replace'
                    j = b0 + int((k - a0) * (b1 - b0) / max(1, a1 - a0))
                    return min(j, b1 - 1), 'approx'
                return None
        return None


# ------------------------------------------------------------------ 定数を集める
SKIP_VALUES = {0x2000000, 0xA000000, 0xC000000, 0xC4EC4EC5, 0xE64F66A8, 0xFFFFFFFF,
               0x08000000, 0x08000001, 0x0A000000,            # ROM の頭（ポインタを作る足し算）
               0x200000, 0x400000, 0x3F0000, 0x3FF000}        # ビットのマスク・BL のとどく距離
# 場所ではなく「範囲の境」として使っている定数（対応ではなく、新しい ROM での境の見当を notes に書く）
BOUNDS = {0x340000: 'プログラムの終わり／スクリプトの範囲の始め（romscan・reach・textwriter・build の走査範囲）',
          0x500000: 'マップのスクリプトの範囲の終わり（reach・textwriter）',
          0x1000000: '文の範囲の終わりの目安（build.patch_inline_first_char・textwriter）',
          0x2A0000: 'form_fixes がポインタをさがすプログラムの範囲の始め', 0x2B0000: 'form_fixes がポインタをさがすプログラムの範囲の終わり',
          0x2B0D00: 'build.py：字の幅の関数（FontFunc）の範囲の始め', 0x2B0F00: 'build.py：字の幅の関数の範囲の終わり'}


def collect():
    out = []
    for f in sorted(glob.glob(os.path.join(HERE, '*.py'))):
        name = os.path.basename(f)
        if name == 'addrmap.py':
            continue
        for i, l in enumerate(open(f, encoding='utf-8'), 1):
            for m in re.finditer(r'0x[0-9A-Fa-f]+', l):
                v = int(m.group(), 16)
                if v < 0x40000 or v in SKIP_VALUES:
                    continue
                e = {'file': name, 'line': i, 'text': l.strip()[:160], 'lit': m.group()}
                if 0x02000000 <= v < 0x04000000:
                    e.update(space='ram', addr=v)
                elif 0x04000000 <= v < 0x08000000:
                    e.update(space='io/vram', addr=v)
                elif 0x08000000 <= v < 0x0C000000:
                    off = (v - 0x08000000) % 0x02000000
                    e.update(space='rom', prefix=v >> 24, thumb=bool(v & 1 and off < OLD_CODE_END),
                             addr=off & ~1 if (v & 1 and off < OLD_CODE_END) else off)
                elif v < 0x02000000:
                    e.update(space='rom', prefix=0, thumb=False, addr=v)
                else:
                    e.update(space='other', addr=v)
                if e['space'] == 'rom' and e['addr'] >= OLD_USED_END:
                    e['space'] = 'free'      # 日本語化のあき領域
                if e['space'] == 'rom' and e.get('prefix', 0) == 0 and e['addr'] in BOUNDS:
                    e['space'] = 'bound'
                out.append(e)
    return out


# ------------------------------------------------------------------ 中身の見当
def describe(d, a):
    """場所の中身の見当（文字列・ポインタ・プログラム・圧縮した絵）"""
    if a < OLD_CODE_END:
        return 'code'
    b = d[a:a + 4]
    if a % 4 == 0 and is_romptr(struct.unpack_from('<I', d, a)[0]):
        return 'ptr'
    if b[:1] in (b'\x10',) and a % 4 == 0:
        return 'lz77?'
    if a % 4 == 0 and (b[0] & 0x0F) in (0x0,) and b[0] >> 4 in (1, 2, 3, 4, 5, 6, 7, 8):
        pass
    e = d.find(b'\xff', a, a + 400)
    if e > a and all(c >= 0x00 and (c >= 0xA1 or c < 0x60 or c in (0xFC, 0xFD, 0xF8, 0xF9, 0xFE, 0xFA, 0xFB)) for c in d[a:e]):
        return 'text?'
    return 'data'


# ------------------------------------------------------------------ 期待するバイト（r.src・expect）
def expected_bytes():
    """ソースの呼び出しから {古い場所: [(期待バイト, file:line, 種類)]} を取り出す（式が評価できるものだけ）"""
    sys.path.insert(0, HERE)
    from charmap import enc
    env = {'enc': enc, 'bytes': bytes, 'struct': struct, 'R': 0x08000000, 'bytearray': bytearray}
    out = collections.defaultdict(list)
    for f in sorted(glob.glob(os.path.join(HERE, '*.py'))):
        name = os.path.basename(f)
        if name == 'addrmap.py':
            continue
        src = open(f, encoding='utf-8').read()
        try:
            tree = ast.parse(src)
        except SyntaxError:
            continue
        # モジュールの定数（NAME = 0x...、NAME = bytes.fromhex(...)）
        consts = dict(env)
        for node in tree.body:
            if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                try:
                    consts[node.targets[0].id] = eval(compile(ast.Expression(node.value), name, 'eval'), {}, consts)
                except Exception:
                    pass

        def ev(x):
            return eval(compile(ast.Expression(x), name, 'eval'), {}, consts)
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            fn = node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, 'id', None)
            if fn not in ('put', 'hook', 'code', 'inplace', 'text', 'same', 'repoint', '_code', 'ptr_is'):
                continue
            if not node.args:
                continue
            try:
                off = ev(node.args[0])
            except Exception:
                continue
            if not isinstance(off, int) or not (0x40000 <= off < OLD_USED_END):
                continue
            exp, what = None, fn
            try:
                if fn == 'put' and isinstance(node.func, ast.Attribute) and len(node.args) >= 3:
                    exp = ev(node.args[2])
                elif fn == 'put' and isinstance(node.func, ast.Name) and len(node.args) >= 3:
                    exp = ev(node.args[2])
                elif fn == 'hook' and len(node.args) >= 2:
                    exp = ev(node.args[1])
                elif fn in ('code', '_code') and len(node.args) >= 3:
                    exp = ev(node.args[2])
                elif fn in ('inplace', 'text') and len(node.args) >= 2:
                    x = ev(node.args[1])
                    exp = enc(x) if isinstance(x, str) else x
                elif fn == 'same' and len(node.args) >= 2:
                    exp = ev(node.args[1])
                elif fn in ('repoint', 'ptr_is') and len(node.args) >= 2:
                    exp = ('ptr', ev(node.args[1]))
            except Exception:
                exp = None
            if exp is None:
                continue
            if isinstance(exp, (bytes, bytearray)):
                exp = bytes(exp)
            out[off].append((exp, '%s:%d' % (name, node.lineno), what))
    # build.py の INPLACE・PTR_TEXT（タプルの表）
    bt = ast.parse(open(os.path.join(HERE, 'build.py'), encoding='utf-8').read())
    for node in bt.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') in ('INPLACE', 'PTR_TEXT'):
            for el in node.value.elts:
                try:
                    t = ast.literal_eval(el)
                except Exception:
                    continue
                if node.targets[0].id == 'INPLACE':
                    out[t[0]].append((enc(t[1]), 'build.py:%d' % el.lineno, 'INPLACE'))
                else:
                    out[t[0]].append((('ptrstr', enc(t[1]) + b'\xff'), 'build.py:%d' % el.lineno, 'PTR_TEXT'))
    return out


# ------------------------------------------------------------------ RAM
def map_ram(M, addr):
    """古い ROM のプログラムの定数で addr（か、すこし前の値）を持つ所を移して、新しい値を読む"""
    votes = collections.Counter()
    used = []
    for back in (0, 4, 8, 0x10, 0x20, 0x40, 0x100, 0x400, 0x1000):
        base_lo = addr - back
        idx = np.nonzero((M.u0[:M.code_end0 // 4] >= base_lo) & (M.u0[:M.code_end0 // 4] <= addr))[0]
        if len(idx) == 0:
            continue
        for i in idx[:40]:
            slot = int(i) * 4
            v = int(M.u0[i])
            ns, sc = M.map_slot(slot)
            if ns is None or sc < 0.55 or ns % 4:
                continue
            nv = struct.unpack_from('<I', M.d1, ns)[0]
            if not (0x02000000 <= nv < 0x04000000):
                continue
            votes[nv + (addr - v)] += 1
            used.append('%X(%X)→%X(%X)' % (slot, v, ns, nv))
        if votes:
            break
    if not votes:
        return {'new': None, 'how': 'プログラムの定数に見つからない', 'conf': 0}
    (best, n), = votes.most_common(1)
    tot = sum(votes.values())
    return {'new': hex(best), 'how': 'code literal %d/%d 票 (%s)' % (n, tot, ', '.join(used[:4])),
            'conf': round(n / tot, 2), 'others': {hex(k): v for k, v in votes.items() if k != best}}


# ------------------------------------------------------------------ まとめ
def check_expect(M, a, new, exp):
    """ソースが確かめている英語版の中身（r.src・expect）が、新しい場所でも同じか"""
    chk = []
    for e, where, what in exp.get(a, []):
        if isinstance(e, tuple) and e[0] == 'ptr':
            p0 = struct.unpack_from('<I', M.d0, a)[0]
            p1 = struct.unpack_from('<I', M.d1, new)[0] if new % 4 == 0 else None
            tgt = e[1] - 0x08000000
            mt = M.match(tgt) if 0 <= tgt < len(M.d0) else {}
            ok_new = p1 is not None and mt.get('new') is not None and p1 - 0x08000000 == mt['new']
            chk.append('%s %s ptr: old %s new %s（先 %X→%s）' % (where, what, 'OK' if p0 == e[1] else 'NG', 'OK' if ok_new else 'NG',
                                                          tgt, hex(mt['new']) if mt.get('new') is not None else '?'))
        elif isinstance(e, tuple) and e[0] == 'ptrstr':
            p1 = struct.unpack_from('<I', M.d1, new)[0] - 0x08000000 if new % 4 == 0 else -1
            ok = 0 <= p1 < len(M.d1) and M.d1[p1:p1 + len(e[1])] == e[1]
            chk.append('%s %s 文 %s' % (where, what, 'new OK' if ok else 'new NG'))
        elif isinstance(e, bytes):
            o_ok = M.d0[a:a + len(e)] == e
            n_ok = M.d1[new:new + len(e)] == e
            s = '%s %s %dB: old %s new %s' % (where, what, len(e), 'OK' if o_ok else 'NG', 'OK' if n_ok else 'NG')
            if not n_ok:
                s += '（新 %s / 期待 %s）' % (M.d1[new:new + min(len(e), 24)].hex(), e[:24].hex())
            chk.append(s)
    return chk


def run(only=None):
    M = Matcher()
    C = CodeMap(M)
    M.code = C
    M.code_end0 = C.ce0
    items = collect()
    exp = expected_bytes()
    addrs = collections.defaultdict(list)
    ram = collections.defaultdict(list)
    other = []
    for e in items:
        if e['space'] == 'rom':
            addrs[e['addr']].append(e)
        elif e['space'] == 'ram':
            ram[e['addr']].append(e)
        else:
            other.append(e)
    for off in exp:
        if off not in addrs:
            f, l = exp[off][0][1].split(':')
            addrs[off].append({'file': f, 'line': int(l), 'text': '(式から求めた場所)', 'lit': hex(off), 'prefix': 0, 'thumb': False})
    if only:
        addrs = {a: addrs.get(a, [{'file': '-', 'line': 0, 'text': '', 'lit': hex(a), 'prefix': 0, 'thumb': False}])
                 for a in only}
    result, unmatched, ambiguous = {}, [], []
    for a in sorted(addrs):
        kind = M.kind_of(a)
        rec = {'kind': kind, 'what': describe(M.d0, a) if kind == 'data' else 'code',
               'refs': sorted({'%s:%d' % (e['file'], e['line']) for e in addrs[a]}),
               'ctx': addrs[a][0]['text'][:100]}
        if any(e.get('thumb') for e in addrs[a]):
            rec['thumb'] = True
        L = None
        if exp.get(a):
            ls = [len(e) for e, _, _ in exp[a] if isinstance(e, bytes)]
            if ls:
                L = max(ls)
        m = M.match(a, kind, L)
        new, conf, how, alts = m.get('new'), m.get('conf', 0), m.get('how'), m.get('alts') or []
        ev = m.get('ev')
        if kind == 'code':
            exact = new is not None and conf >= 0.9 and ev and ev.get('core', 0) >= 0.999
            if exact:
                how = 'code-bytes（バイトがそのまま）'
            else:
                n2, h2, c2 = C.map_addr(a)
                if n2 is not None:
                    new, how, conf, alts = n2, h2, c2, []
                    ev = M.evaluate(a, new - a, 'code')
                else:
                    new, how, conf = None, h2, 0.0
                    s0, _ = C.F0.func_of(a)
                    cand = C.votes.get(s0, {}) if s0 is not None else {}
                    if cand:
                        rec['func_candidates'] = ['%X (票 %.1f, 似かた %.2f)' % (g, w, C.similar(s0, g)[0])
                                                  for g, w in collections.Counter(cand).most_common(3)]
            s0, e0 = C.F0.func_of(a)
            if s0 is not None:
                rec['func'] = '0x%X+0x%X' % (s0, a - s0)
        else:
            if new is None or conf < 0.8 or alts:
                pa = M.via_ptr_anchor(a)
                if pa:
                    best, used = pa
                    cand, w = best[0]
                    margin = len(best) == 1 or best[1][1] < w * 0.6
                    if w >= 0.9 and margin:
                        ev2 = M.evaluate(a, cand - a, kind)
                        Lc = L or M.core_len(a, kind)
                        ev2['core'] = M.core_score(a, cand - a, Lc, kind)
                        sc = M.overall(ev2)
                        if new is not None and cand == new:
                            conf = max(conf, 0.92)
                            how += ' + ポインタの目印 一致'
                            alts = []
                        elif sc >= 0.5 or new is None or conf < 0.6:
                            new, ev, alts = cand, ev2, []
                            how = 'ptr-anchor（%s、票 %.1f）中身 %.2f まわり %.2f' % (' '.join(used[:3]), w, ev2['core'], sc)
                            conf = round(min(0.95, 0.6 + 0.15 * min(w, 2)) * (0.6 + 0.4 * sc), 3)
            if (new is None or conf < 0.8 or alts) and rec['what'] == 'text?':
                Lc = L or M.core_len(a, kind)
                fr = M.via_func_ref(a, Lc)
                if fr:
                    if new is not None and fr[0] == new:
                        conf = max(conf, fr[2])
                        how += ' + ' + fr[1]
                    else:
                        new, how, conf = fr
                        ev, alts = M.evaluate(a, new - a, kind), []
            if new is None or conf < 0.8 or alts:
                x = M.via_xref(a, back=0 if rec['what'] == 'text?' else 0x400)
                if x:
                    xn, n, tot, start, det = x
                    if new is not None and xn == new:
                        conf = max(conf, 0.9)
                        how += ' + xref 一致'
                        alts = []
                    elif n / tot >= 0.6:
                        ev2 = M.evaluate(a, xn - a, kind)
                        Lc = L or M.core_len(a, kind)
                        cs = M.core_score(a, xn - a, Lc, kind)
                        ev2['core'] = cs
                        sc = M.overall(ev2)
                        if new is None or conf < 0.6 or cs > (ev or {}).get('core', 0) or \
                                (cs >= 0.999 and sc >= M.overall(ev) - 0.05):
                            new = xn
                            how = 'xref（%X を指すポインタ %d/%d: %s）中身 %.2f まわり %.2f' % (start, n, tot, ' '.join(det[:3]), cs, sc)
                            conf = round(min(0.95, 0.55 + 0.4 * n / tot) * (0.5 + 0.5 * cs), 3)
                            ev, alts = ev2, []
        # ポインタの語：指す先が合わないなら、先を指す語をさがしなおす
        realptr = False
        if a % 4 == 0 and is_romptr(struct.unpack_from('<I', M.d0, a)[0]):
            t0 = struct.unpack_from('<I', M.d0, a)[0] - 0x08000000
            realptr = t0 < C.ce0 or t0 % 4 == 0 or M.d0[t0 - 1] in (0xFF, 0x00) or bool(M.refs_to(t0)[1:])
        if realptr:
            t1 = M.map_target(t0)
            okp = new is not None and new % 4 == 0 and t1 is not None and struct.unpack_from('<I', M.d1, new)[0] == 0x08000000 + t1
            if not okp:
                ps = M.ptr_slot_search(a)
                if ps:
                    new, how, conf = ps[0], ps[1] + ('（前の答え %s）' % hex(new) if new is not None else ''), ps[2]
                    ev, alts = M.evaluate(a, new - a, kind), []
                elif new is not None and t1 is not None:
                    conf = min(conf, 0.5)
                    how += '（指す先が合わない）'
        rec.update(new=hex(new) if new is not None else None, how=how, conf=round(conf, 3))
        if new is not None:
            ev = ev or M.evaluate(a, new - a, kind)
            rec['win'] = {k: round(v, 2) if isinstance(v, float) else v for k, v in ev.items()}
            rec['same_bytes'] = ev['same']
            if alts:
                rec['alts'] = alts
            # ポインタの語なら、指す先も移して比べる
            if a % 4 == 0 and kind == 'data' and is_romptr(struct.unpack_from('<I', M.d0, a)[0]) and new % 4 == 0:
                t0 = struct.unpack_from('<I', M.d0, a)[0] - 0x08000000
                t1 = struct.unpack_from('<I', M.d1, new)[0] - 0x08000000
                if t0 < C.ce0:
                    mt = C.pair.get(t0 & ~1)
                    tm = (mt + (t0 & 1)) if mt is not None else None
                else:
                    mm = M.match(t0)
                    tm = mm.get('new') if mm.get('conf', 0) >= 0.6 else None
                rec['ptr'] = {'old_target': hex(t0), 'new_value': hex(t1), 'target_mapped': hex(tm) if tm is not None else None}
                rec['ptr_ok'] = tm is not None and tm == t1
            chk = check_expect(M, a, new, exp)
            if chk:
                rec['check'] = chk
                rec['check_ok'] = all('new NG' not in c for c in chk)
                if not rec['check_ok']:
                    rec['needs_update'] = True
                    Lc = L or M.core_len(a, kind)
                    if kind == 'data' and M.core_score(a, new - a, Lc, kind) < 0.5 and not any('ptr' in c or '文' in c for c in chk):
                        rec['conf'] = min(rec['conf'], 0.4)
                        rec['how'] += '（期待する中身が新しい場所にない）'
        result['0x%X' % a] = rec
        if rec['new'] is None or rec['conf'] < 0.6:
            unmatched.append('0x%X' % a)
        elif alts:
            ambiguous.append('0x%X' % a)
    ramres = {}
    for v in sorted(ram):
        x = map_ram(M, v)
        x['refs'] = sorted({'%s:%d' % (e['file'], e['line']) for e in ram[v]})
        x['ctx'] = ram[v][0]['text'][:100]
        ramres['0x%X' % v] = x
    return M, result, ramres, unmatched, ambiguous, other


def make_notes(M, other):
    import zlib
    C = M.code
    notes = {}
    d1 = M.d1
    e = len(d1) - 1
    while d1[e] == 0xFF:
        e -= 1
    notes['new_used_end'] = hex(e + 1)
    notes['new_free_tail'] = '0x%X〜0x2000000（%d バイト）' % (e + 1, len(d1) - e - 1)
    notes['free_space'] = ('v1.0.1 は 0x1F7AAAC から後ろがあいていたが、v1.0.4 は 0x%X まで使っている。'
                           'build.py の CODE_BASE 0x1F80000・DATA_BASE 0x1F90000 は v1.0.4 では ゲームのデータの上になる。'
                           '日本語化が使う量（v1.0.1 の work/journey_jp.gba：プログラム 約 0x61E0、データ 約 0x18690）に'
                           '後ろのあき（%d バイト）だけでは足りない' % (e + 1, len(d1) - e - 1))
    notes['crc32_new'] = '%08X（build.py の 0xE64F66A8 チェックを変える）' % zlib.crc32(d1)
    notes['code_end'] = {'old': hex(C.ce0), 'new': hex(C.ce1)}
    notes['functions'] = {'old': len(C.F0.starts), 'new': len(C.F1.starts), 'paired': len(C.pair)}
    b = {}
    for v, why in BOUNDS.items():
        m = M.match(v, 'data' if v >= C.ce0 else 'code')
        b['0x%X' % v] = {'why': why, 'new_guess': hex(m['new']) if m.get('new') is not None else None,
                         'conf': m.get('conf'), 'how': m.get('how')}
    b['0x340000']['new_guess_note'] = 'プログラムの終わりは v1.0.4 では 0x%X（v1.0.1 は 0x%X）' % (C.ce1, C.ce0)
    notes['bounds'] = b
    notes['gfx_cache'] = ('work/gfx/*.bin は v1.0.1 の場所の名前（%07X_%X.bin）で、v1.0.1 の ROM から展開したもの。'
                          'v1.0.4 では場所が変わるので作りなおす（gfx_cache.py は roms/journey.gba を直に開く）')
    notes['other_constants'] = len(other)
    return notes


def main():
    only = [int(x, 16) for x in sys.argv[1:]]
    M, result, ramres, unmatched, ambiguous, other = run(only or None)
    if only:
        for k, v in result.items():
            print(k, json.dumps(v, ensure_ascii=False, indent=1))
        return
    notes = make_notes(M, other)
    cnt = collections.Counter('unmatched' if k in unmatched else 'ambiguous' if k in ambiguous else
                              'high' if v['conf'] >= 0.9 else 'medium' for k, v in result.items())
    out = {'old': 'roms/journey.gba (v1.0.1)', 'new': 'roms/journey_v104.gba (v1.0.4)',
           'summary': dict(cnt, total=len(result), code=sum(1 for v in result.values() if v['kind'] == 'code'),
                           check_ng=sum(1 for v in result.values() if v.get('check_ok') is False)),
           'notes': notes,
           'map': result, 'ram': ramres,
           'unmatched': unmatched, 'ambiguous': ambiguous,
           'other_constants': [{'ref': '%s:%d' % (e['file'], e['line']), 'value': e['lit'], 'space': e['space'],
                                'ctx': e['text'][:100]} for e in other]}
    json.dump(out, open(OUT, 'w'), ensure_ascii=False, indent=1)
    n = len(result)
    hi = sum(1 for v in result.values() if v['new'] and v['conf'] >= 0.9)
    print('場所 %d（conf≥0.9: %d、unmatched %d、ambiguous %d）RAM %d → %s' % (n, hi, len(unmatched), len(ambiguous), len(ramres), OUT))


if __name__ == '__main__':
    main()
