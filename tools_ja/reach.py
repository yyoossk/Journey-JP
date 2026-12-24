"""Journey のマップの表 → イベント → スクリプトをたどって、使われている文章の場所を集める
（エメラルドから残っているだけの文章と、Journey で本当に出る文章を分けるため）。
スクリプトの中は 1 バイトずつ見て、ROM を指す 4 バイトがあれば、その先が文章なら記録し、
スクリプトの場所（SCRIPT_LO〜SCRIPT_HI）ならさらにたどる。多めに拾うのはかまわない。

  python3 -I tools_ja/reach.py --missing [日本語版.gba]
    … 画面に出るのに英語のまま残っている文を一覧にする（英語版 v1.0.4 とくらべる）。
      1) マップ・std スクリプトから命令を読んでたどれる文（script_guard と同じ読み方）
      2) 表・プログラムの定数から指される英語の文で、となりの文が訳されているもの（同じ表の訳しのこし）
      3) 日本語の字に ない記号（かっこ・% など）だけの きれはし（日本語の字で「シ」「ス」などに化ける）
      4) 1) で たどれる multichoice の えらぶ窓の 項目（multichoice の表の中だけから 指される文）
    エメラルドだけの機能（テレビ・マッチコール・でし・バトルフロンティア・コンテスト・ひみつきち・
    ポロック・デバッグのメニュー など）の表は 2) で出ても訳さない（Journey では出ない。v1.0.4 で調べた）"""
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from fr_align import maps, is_text, u32, R

from textwriter import SCRIPT_LO, SCRIPT_HI   # v1.0.4 の範囲


def reachable(d):
    seen = set()
    texts = set()
    stack = []

    def push(p):
        if SCRIPT_LO <= p < SCRIPT_HI and p not in seen:
            seen.add(p)
            stack.append(p)

    for h in maps(d):
        ev = u32(d, h + 4) - R
        if not (0 <= ev < len(d) - 20):
            continue
        nobj, nwarp, ncoord, nbg = d[ev], d[ev + 1], d[ev + 2], d[ev + 3]
        lists = [u32(d, ev + 4 + 4 * k) - R for k in range(4)]
        for l, n, size, off in ((lists[0], nobj, 24, 16), (lists[2], ncoord, 16, 12), (lists[3], nbg, 12, 8)):
            if not (0 <= l < len(d)):
                continue
            for k in range(min(n, 64)):
                s = u32(d, l + size * k + off) - R
                push(s)
        ms = u32(d, h + 8) - R
        if 0 <= ms < len(d) - 100:
            for k in range(20):
                if d[ms + 5 * k] == 0:
                    break
                p = u32(d, ms + 5 * k + 1) - R
                if d[ms + 5 * k] in (2, 4) and 0 <= p < len(d):
                    for m in range(30):
                        if u32(d, p + 8 * m) & 0xFFFF == 0:
                            break
                        push(u32(d, p + 8 * m + 4) - R)
                else:
                    push(p)
    while stack:
        a = stack.pop()
        for i in range(0, 300):
            if a + i + 4 > len(d):
                break
            v = u32(d, a + i) - R
            if SCRIPT_LO <= v < 0x2000000:
                if is_text(d, v):
                    texts.add(v)
                else:
                    push(v)
    return texts


def _english(seg):
    import re
    from charmap import dec
    s = re.sub(r'\{[^}]*\}', '', dec(seg))
    letters = sum(1 for c in s if c.isascii() and c.isalpha())
    return letters >= 3 and letters / max(1, len(s)) > 0.45 and re.search(r'[A-Za-z]{2}', s)


MC_TABLE = 0xF954B0       # sMultichoiceLists（v1.0.4。{項目の表, 数} が 8 バイトずつ。0x228B14 などの定数が指す）


def _multichoice_missing(src, jp, w):
    """たどれる multichoice の 項目の 文で、英語版と 同じ場所・同じバイトの 英語のままの もの"""
    from charmap import dec
    assert struct.unpack_from('<I', src, 0x228B14)[0] == R + MC_TABLE
    tab = struct.unpack_from('<I', jp, 0x228B14)[0] - R      # 日本語版で 表を うつしていれば そちら
    ids = {}
    for a in w.ins:
        if src[a] in (0x6F, 0x70, 0x71):
            ids.setdefault(src[a + 3], a)
    out = []
    for mc in sorted(ids):
        lp, n = struct.unpack_from('<II', jp, tab + 8 * mc)
        if not (R <= lp < R + len(jp)) or n > 40:
            continue
        for k in range(n):
            t = struct.unpack_from('<I', jp, lp - R + 8 * k)[0] - R
            if not (0 <= t < len(src)):
                continue
            e = src.find(b'\xff', t, t + 200)
            if e > t and jp[t:e] == src[t:e] and _latin(src[t:e]):
                out.append(('mc%02X@%X' % (mc, ids[mc]), t, dec(src[t:e])))
    return out


def _latin(seg):
    """英語の 字が 1 つでも ある（窓の 文は「B1f」「Bicycle ¥1,000,000」の ように 短く、_english に かからない）"""
    import re
    from charmap import dec
    return re.search(r'[A-Za-z]', re.sub(r'\{[^}]*\}', '', dec(seg))) is not None


def missing(src, jp):
    """(種類, 場所, 英語) の一覧。src は英語版 v1.0.4、jp は日本語版"""
    import collections
    from charmap import dec
    import script_guard as sg
    out = []
    # 1) マップ・std スクリプトから（推測のたどりはしない）
    w = sg.Walker(src).run(spec=False)
    by_t = collections.defaultdict(list)
    for p in w.ptr:
        by_t[struct.unpack_from('<I', src, p)[0] - R].append(p)
    for t in sorted(w.texts):
        e = src.find(b'\xff', t, t + 2000)
        if e > t and jp[t:e] == src[t:e] and _english(src[t:e]):
            if any(struct.unpack_from('<I', jp, p)[0] == R + t for p in by_t.get(t, ())):
                out.append(('script', t, dec(src[t:e])))
    # 4) マップ・std スクリプトから たどれる multichoice（0x6F/0x70/0x71）の えらぶ窓の 文
    #    （multichoice の表 → 項目の表 → 文。表の中だけから指される文は 1)・2) に かからない）
    for kind, t, en in _multichoice_missing(src, jp, w):
        out.append((kind, t, en))
    # 2) 表・定数の 4 バイトそろえのポインタ（スクリプトの範囲の外にあるもの）
    import numpy as np
    a = np.frombuffer(jp[:len(jp) // 4 * 4], dtype=np.uint32)
    a0 = np.frombuffer(src[:len(src) // 4 * 4], dtype=np.uint32)
    idx = np.nonzero((a == a0) & (a0 >= R + SCRIPT_LO) & (a0 < R + SCRIPT_HI))[0]

    def done(i):
        """i 番目の 4 バイトが英語の文を指していて、日本語版で訳されているか（True / False / 文でない None）"""
        if not (0 <= i < len(a0)) or not (R <= a0[i] < R + 0x2000000):
            return None
        t = int(a0[i]) - R
        e = src.find(b'\xff', t, t + 400)
        if e <= t or src[t - 1] != 0xFF or not _english(src[t:e]):
            return None
        return bool(a[i] != a0[i] or jp[t:e] != src[t:e])
    seen = set()
    for i in idx.tolist():
        p = 4 * i
        if SCRIPT_LO <= p < SCRIPT_HI or done(i) is not False:
            continue
        t = int(a0[i]) - R
        near = [done(k) for k in range(i - 6, i + 7) if k != i]
        if near.count(True) >= 2 and t not in seen:
            seen.add(t)
            out.append(('table@%X' % p, t, dec(src[t:src.find(b'\xff', t)])))
    # 3) 記号だけの きれはし（プログラムの定数から）
    lits = set()
    for x in range(0, SCRIPT_LO - 1, 2):
        h = src[x] | src[x + 1] << 8
        if h & 0xF800 == 0x4800:
            lits.add(((x + 4) & ~3) + (h & 0xFF) * 4)
    for p in sorted(lits):
        if p + 4 > len(src):
            continue
        v = struct.unpack_from('<I', jp, p)[0]
        if v != struct.unpack_from('<I', src, p)[0] or not (R <= v < R + len(src)):
            continue
        t = v - R
        e = src.find(b'\xff', t, t + 8)
        seg = src[t:e]
        if 0 < e - t <= 3 and src[t - 1] == 0xFF and jp[t:e] == seg and any(c in (0x5B, 0x5C, 0x5D, 0x85, 0x86) for c in seg):
            out.append(('code@%X' % p, t, dec(seg)))
    return out


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--missing':
        src = open(os.path.join(HERE, '..', 'roms', 'journey_v104.gba'), 'rb').read()
        jp = open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, '..', 'work', 'journey_jp.gba'), 'rb').read()
        for kind, t, en in missing(src, jp):
            print('%-14s %07X  %s' % (kind, t, en[:90]))
        sys.exit(0)
    # 環境変数 JOURNEY_SRC で別の版の ROM を指定できる（なしなら roms/journey.gba）
    d = open(os.environ.get('JOURNEY_SRC') or os.path.join(HERE, '..', 'roms', 'journey.gba'), 'rb').read()
    t = reachable(d)
    print(len(t))
