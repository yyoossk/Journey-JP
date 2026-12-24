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
      5) C の プログラムから だけ 呼ばれる スクリプトの 文（ScriptContext_SetupScript(EventScript_…) の 定数から
         たどる。マップから たどれないので 1) に かからない。むしよけが きれた・ポケトレで 見つからない など）
      6) 「基準の アドレス ＋ ずれ」で 指す 文（ldr rX,=基準 の あと adds で ずらす。定数は 文の アドレス では
         ないので ポインタを さがしても 見つからない。シーギャロップの「Other」・ブラックジャックの 下の帯 など）
    「訳した」かは バイトが 英語版と ちがうか では なく、英字が 同じ 場所に 残っているか で 見る
    （「’」「.」「!」だけ 日本語の 字に かわった 英語の 文が「訳した」と みなされて 1)・2)・4) に かからなかった。
     もらいものの「received ¥」・ふしぎなおくりものの 見出し・「Don’t have」）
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


def _same_en(src, jp, t, e):
    """jp の t〜e が まだ 英語の まま か（英語版と 同じ 長さで、英字の バイトが 同じ 場所に 同じ。
    「’」「.」「!」など 記号だけ 日本語の 字に かわった ものも 英語の まま と みなす）"""
    if e >= len(jp) or jp[e] != 0xFF or 0xFF in jp[t:e]:
        return False
    return all(jp[i] == src[i] for i in range(t, e) if 0xBB <= src[i] <= 0xEE)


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
            if e > t and _same_en(src, jp, t, e) and _latin(src[t:e]):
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
        if e > t and _same_en(src, jp, t, e) and _english(src[t:e]):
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
    idx = np.nonzero((a == a0) & (a0 >= R + SCRIPT_LO) & (a0 < R + len(src)))[0]

    def done(i):
        """i 番目の 4 バイトが英語の文を指していて、日本語版で訳されているか（True / False / 文でない None）"""
        if not (0 <= i < len(a0)) or not (R <= a0[i] < R + 0x2000000):
            return None
        t = int(a0[i]) - R
        e = src.find(b'\xff', t, t + 400)
        if e <= t or not (src[t - 1] == 0xFF or (src[t - 1] == 0 and t % 4 == 0)) or not _english(src[t:e]):
            return None
        return bool(a[i] != a0[i] or not _same_en(src, jp, t, e))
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
    # 5) C の プログラムから だけ 呼ばれる スクリプト
    out += _code_script_missing(src, jp)
    # 6) 基準の アドレス ＋ ずれ で 指す 文
    out += _anchor_missing(src, jp)
    return out


# 5) で 出ても Journey では 出ない もの（スクリプトの 場所 → わけ。v1.0.4 で 調べた）。
#   調べ方：GetInteractedMetatileScript（0x8153F08）の メタタイルの 種類は、マップに 置いた タイルの 種類
#   （レイアウトの +0x18 が 1 なら 属性 u32・0x1FF、2 なら u16・0xFF、どちらも 1 つめの 絵の 数 640）に ない もの
CODE_SCRIPT_UNUSED = {
    0x3EE4F2: 'ひみつのちから（エメラルドだけ）',
    0x34E1CD: 'ひみつきち', 0x34E26E: 'ひみつきちの PC（メタタイル 0xB1 が ない）',
    0x34E371: 'ひみつきちの かざり（メタタイル 0xBF が ない）',
    0x34BE96: 'ルネの とびら（メタタイル 0xEA が ない）', 0x41B0D0: 'ポロックの えさば（0x87 が ない）',
    0x37C35D: 'からくりやしきの とびら（0x8C が ない）', 0x4090DC: 'ランニングシューズの せつめいしょ（0x8E が ない）',
    0x3EA922: 'ポケモンの えほん（0xE0 が ない）', 0x3EA93D: 'つぼ（0xE3 が ない）', 0x3EA958: 'せっけいず（0xE6 が ない）',
    0x43E479: 'テストの かんばん',
    0x34ED84: 'タイドリップごう（マップが ない）', 0x379FC7: 'さいはてのことう の ミュウ（マップ 26.57 が ない）',
    0x3ECD4D: 'きのみの き（マップに きのみの きが ない）',
}


def _code_script_missing(src, jp):
    """C の プログラムと 定数（SCRIPT_LO より 前）の 4 バイトそろえの ポインタから 読める スクリプト
    （script_guard の 推測の たどり）の 文で、英語の まま の もの。0x3E7000〜0x3EA000 は デバッグの メニュー"""
    import script_guard as sg
    from charmap import dec
    w = sg.Walker(src).run(spec=True)
    w0 = sg.Walker(src).run(spec=False)
    out, seen = [], set()
    for a in sorted(w.ins):
        if a in w0.ins:
            continue
        root = w.block_root.get(a)
        why = w.origin.get(root, '').split(' > ')[0]
        if not why.startswith('pointer@') or int(why[8:], 16) >= SCRIPT_LO:
            continue
        top = int(why[8:], 16)
        rs = struct.unpack_from('<I', src, top)[0] - R
        if rs in CODE_SCRIPT_UNUSED or 0x3E7000 <= rs < 0x3EA000:
            continue
        n, args, name = w.decode(a)
        for o, k in args or ():
            if k != 'T':
                continue
            t = struct.unpack_from('<I', src, o)[0] - R
            if struct.unpack_from('<I', jp, o)[0] != R + t or t in seen:
                continue
            e = src.find(b'\xff', t, t + 2000)
            if e > t and _same_en(src, jp, t, e) and _english(src[t:e]):
                seen.add(t)
                out.append(('code-script@%X' % top, t, dec(src[t:e])))
    return out


# 6) で 出ても Journey では 出ない・直さなくて よい もの（文の 場所 → わけ）
ANCHOR_UNUSED = {
    0x5620DC: 'きのみブレンダー', 0x562104: 'きのみブレンダー', 0x5638EC: 'きのみの プログラムの 更新',
    0x56F33C: '文の 途中', 0x5B0170: 'サウンドテスト（デバッグ）', 0x5B019C: 'サウンドテスト（デバッグ）',
    0x5B0404: 'デバッグ', 0x5B3F40: 'エメラルドだけ', 0x5B3F44: 'エメラルドだけ', 0x5B4364: 'エメラルドだけ',
    0x5B4368: 'エメラルドだけ', 0x5B4788: 'エメラルドだけ', 0x5B478C: 'エメラルドだけ', 0x5B479C: 'エメラルドだけ',
    0x6FF678: 'エメラルドだけ（ミクリ）', 0x8BF5C0: '文の 色の 表（文 では ない）', 0x96E180: '文 では ない',
    0x9C0914: '「HP」（日本版も HP）', 0xF75A40: 'デバッグ', 0xF7B6B4: 'エメラルドだけ（リボン）',
    0xFA4179: 'フロンティアパス', 0xFA6234: 'エメラルドの つよさを みる 画面（Journey は べつの 画面）',
    0xFAFE6C: 'エメラルドの つよさを みる 画面', 0x11CB12C: 'トレーナーカードの「ID No.」（日本版も IDNo.）',
    0x5620B4: 'きのみブレンダー', 0x5620C0: 'きのみブレンダー', 0x5620EC: 'きのみブレンダー', 0x5620F4: 'きのみブレンダー',
    0x5620FC: 'きのみブレンダー', 0x562118: 'きのみブレンダー', 0x562128: 'きのみブレンダー', 0x562138: 'きのみブレンダー',
    0x562208: 'きのみブレンダー', 0x56222C: 'きのみブレンダー', 0x5638D0: 'きのみの プログラムの 更新',
    0x8D6D20: 'キャンプの むかしばなしの 表（文は ポインタを かえて 訳して ある）', 0x8D6D28: 'キャンプの むかしばなしの 表',
    0x96E178: '文 では ない', 0x9C0914: '「HP」', 0xF75A34: 'デバッグ', 0xF79028: 'ポケナビ', 0xF79038: 'ポケナビ',
    0xF7B6B8: 'エメラルドだけ（リボン）', 0xFA0710: 'ステへんこうの 見出し（v105_battle が 読む所を かえた）',
    0xFA90F0: '「PP」', 0xFAD900: '文 では ない', 0xFAFE68: 'エメラルドの つよさを みる 画面',
    0x11C0758: 'つうしん こうかん', 0x11C0760: 'つうしん こうかん', 0x1242D2C: 'ユニオンルーム', 0x1242D34: 'ユニオンルーム',
    0x1242FF0: 'ユニオンルーム', 0x1243698: 'ユニオンルーム', 0x1243774: 'ユニオンルーム', 0x124377C: 'ユニオンルーム',
}


def _anchor_missing(src, jp):
    """日本語版の プログラム（0x2A8B00 まで）を 1 命令ずつ 読み、ldr rX,[pc] で 入れた 定数に adds で 足した
    アドレスが 英語の まま の 文の 始まりを 指す もの（レジスタの 中身は 分岐を 見ずに 前から 追う だけ）"""
    from charmap import dec
    hw = lambda o: jp[o] | jp[o + 1] << 8
    regs, found = {}, {}
    o = 0
    while o < 0x2A8B00:
        h = hw(o)
        if h & 0xF800 == 0x4800:                                   # ldr rd, [pc, #imm]
            regs[(h >> 8) & 7] = struct.unpack_from('<I', jp, ((o + 4) & ~3) + (h & 0xFF) * 4)[0]
        elif h & 0xFFC0 in (0x1C00, 0x0000):                       # movs rd, rs
            rs, rd = (h >> 3) & 7, h & 7
            if rs in regs:
                regs[rd] = regs[rs]
            else:
                regs.pop(rd, None)
        elif h & 0xFF00 == 0x4600:                                 # mov（上の レジスタ）
            rs, rd = (h >> 3) & 15, (h & 7) | ((h >> 4) & 8)
            if rs in regs:
                regs[rd] = regs[rs]
            else:
                regs.pop(rd, None)
        elif h & 0xF800 == 0x3000:                                 # adds rd, #imm8
            rd = (h >> 8) & 7
            if rd in regs:
                regs[rd] += h & 0xFF
                found.setdefault(regs[rd], o)
        elif h & 0xFE00 == 0x1C00:                                 # adds rd, rn, #imm3
            rn, rd = (h >> 3) & 7, h & 7
            if rn in regs:
                regs[rd] = regs[rn] + ((h >> 6) & 7)
                found.setdefault(regs[rd], o)
            else:
                regs.pop(rd, None)
        elif h & 0xF800 == 0xF000:                                 # bl（r0〜r3・r12・lr は こわれる）
            for k in (0, 1, 2, 3, 12, 14):
                regs.pop(k, None)
            o += 4
            continue
        elif h & 0xFF00 == 0xBD00 or h & 0xFF80 == 0x4700:         # pop {pc} / bx：関数の おわり
            regs = {}
        elif h & 0xE000 == 0x2000 or h & 0xF800 in (0x6800, 0x7800, 0x8800, 0x9800) or h & 0xFE00 in (0x5800, 0x5A00, 0x5C00, 0x5E00) \
                or h & 0xE000 == 0x0000 or h & 0xFC00 == 0x4000:  # rd（下の 3 ビット・8〜10 ビット）を こわす 命令
            regs.pop(((h >> 8) & 7) if h & 0xF000 in (0x2000, 0x3000, 0x9000) else h & 7, None)
        o += 2
    out = []
    for v, at in sorted(found.items()):
        t = v - R
        if not (0 < t < len(src)) or t in ANCHOR_UNUSED or not (src[t - 1] in (0xFF, 0x00) or t % 4 == 0):
            continue
        e = src.find(b'\xff', t, t + 300)
        if e <= t or not _same_en(src, jp, t, e) or not _latin(src[t:e]):
            continue
        seg = src[t:e]
        if sum(1 for c in seg if 0xBB <= c <= 0xEE) < max(2, len(seg) // 2):
            continue
        out.append(('anchor@%X' % at, t, dec(seg)))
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
