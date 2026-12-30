"""ポインタの付けかえの点検（英語版と日本語版でちがう 4 バイトのうち、英語版の値が ROM のポインタのもの）で
見つかった、文章でない所の付けかえを英語版にもどす。場所は Journey v1.0.4。

  build.py から  ptr_audit_fix.patch(r, enc, alloc_raw, tw)  で呼ぶ（bag_info_fixes の あと、ROM を書き出す前）。

  v1.0.1 で見つかった 4 つの なかま を、v1.0.4 では 場所を決めうちせずに さがす（v1.0.4 は作り直しで、
  同じ 4 バイトが 文のアドレスの形に なるかは 場所しだい）:
  1. C のコードが データの まとまりの 頭（section anchor）として使っている 文のアドレス
     （v1.0.1 の「Peekaboo!」0x91A1CD8。v1.0.4 では「Peekaboo!」（0xFA3590）を指すのは 本当の文の
     1 か所（0x82A046C）だけで、頭としては使われていない）。点検で見つかったものを RESTORE に書く。
  2. 音の波形（DirectSound の サンプル）の中で、たまたま 文のアドレスと同じ形だった 4 バイト
     → 音色の表（12 バイトの音色。0x00/0x08/0x10/0x18 の 種類＋波形の ポインタ）から 波形を集め、
       その中身が 英語版と ちがっていたら もどす（波形は 日本語化で かえる所が ない）
  3. マップの スクリプトの 条件の表（変数・値・スクリプトの 8 バイトおき）の中の
     「…08 | 87 40 xx」（スクリプトの アドレスの 上の バイト＋変数）が、文の アドレスの形になって
     付けかえられたもの → 表の形（前後の 8 バイトおきに 同じ形）を確かめて もどす
  4. 地図の 場所の名前（0xF8C3B4・0x8D784C）の「Power Plant」（0x8442B15）が、看板の文と同じ 英語の文なので
     看板の訳「ここは むじん はつでんしょ」になる → 場所の名前「むじんはつでんしょ」へ。
  5. ポケモンの 絵と 色（gSpeciesInfo の +0x58〜+0x80：おもて・うしろの 絵、色・色ちがいの 色、アイコン、
     メスの 絵・色・アイコン、あしあと）の中で、たまたま 文のアドレスと同じ形だった 4 バイト（v1.0.3 で 直す）
     → それぞれの 頭から、英語版で つぎに ポインタで 指される 所（と 大きさの 上限）までの 中身が
       英語版と ちがっていたら もどす（絵と 色は 日本語化で かえる所が ない）。
       v1.0.2 までは ムゲンダイナ（1229）の 色の 2・3 ばんめ（0x8AE6CF4。「Bye-bye!」0x8422444 の 形）と、
       ナマコブシ（771）の おもての 絵の 中（0x8B6BEB4。「Go! {FD 05}!」0x85306EC の 形）が こわれていた

英語版と同じ中身か（r.src）を確かめてから書く。ちがうときは書かずに知らせる（skipped）。
"""
import struct
import collections

R = 0x08000000

# (ポインタの場所, 英語版の値, わけ)  … 点検で見つかった、決めうちで もどす所
RESTORE = [
]

POWER_PLANT_EN = 0x08442B15
POWER_PLANT_SLOTS = (0xF8C3B4, 0x8D784C)


def find_waves(d):
    """音色の表から DirectSound の波形を集める {波形の頭: 大きさ}。
    音色：+0 種類（0x00・0x08・0x10・0x18）、+4 波形の ポインタ。波形：+0 0（+3 は 0 か 0x40）、+4 周波数、
    +8 ループの始め、+12 大きさ、+16 から 中身"""
    import numpy as np
    L = len(d)
    a = np.frombuffer(d, dtype=np.uint8)
    w = np.frombuffer(d[:L - L % 4], dtype='<u4')
    idx = np.nonzero(np.isin(a[0:len(w) * 4:4], (0x00, 0x08, 0x10, 0x18)))[0]
    idx = idx[idx + 1 < len(w)]
    ptr = w[idx + 1]
    ok = (ptr >= R) & (ptr < R + L) & (ptr % 4 == 0)
    idx, ptr = idx[ok], (ptr[ok] - R).astype(np.int64)
    ok = ptr + 16 <= L
    idx, ptr = idx[ok], ptr[ok]
    head = w[ptr // 4]
    ok = (head & 0x00FFFFFF) == 0
    ok &= ((head >> 24) == 0) | ((head >> 24) == 0x40)
    idx, ptr = idx[ok], ptr[ok]
    freq, loop, size = w[ptr // 4 + 1], w[ptr // 4 + 2], w[ptr // 4 + 3]
    ok = (freq >= 0x100000) & (freq < 0x10000000) & (size >= 0x40) & (size < 0x200000) & (loop <= size)
    ok &= ptr + 16 + size <= L
    idx, ptr, size = idx[ok], ptr[ok], size[ok]
    if not len(idx):
        return {}
    # 音色の表は かたまっている。音色の場所の まん中から 2MB より遠い ものは ほかのデータの まちがい
    mid = int(np.median(idx * 4))
    waves = {}
    for i, p, sz in zip(idx.tolist(), ptr.tolist(), size.tolist()):
        if abs(i * 4 - mid) <= 0x200000:
            waves[p] = sz
    return waves


def restore_waves(r):
    n = 0
    src, d = r.src, r.d
    for p, sz in sorted(find_waves(src).items()):
        a, b = p, p + 16 + sz
        if bytes(d[a:b]) != src[a:b]:
            k = a
            while k < b:
                if d[k] != src[k]:
                    e = k
                    while e < b and d[e] != src[e]:
                        e += 1
                    print('  ptr_audit_fix: 音の波形 %07X の中 %07X〜%07X を もどした' % (p, k, e))
                    d[k:e] = src[k:e]
                    n += 1
                    k = e
                else:
                    k += 1
    return n


def restore_script_tables(r, skip=None):
    """マップの スクリプトの 条件の表（u16 変数・u16 値・u32 スクリプト の 8 バイトおき）の中で、
    「スクリプトの アドレスの 上の バイト（08/09）＋次の 変数（0x40xx・0x80xx）＋値の下の バイト」の
    そろっていない 4 バイトが 文の アドレスと みなされて 付けかえられ、スクリプトの アドレスが こわれた所を もどす"""
    import numpy as np
    src, d = r.src, r.d
    a = np.frombuffer(src, dtype=np.uint8)
    b = np.frombuffer(bytes(d), dtype=np.uint8)
    n = 0
    P = lambda o: struct.unpack_from('<I', src, o)[0]
    ok = lambda v: R <= v < R + len(src)
    ch = a != b
    win = ch.copy()                            # q から 4 バイトの どこかが 変わった
    for k in (1, 2, 3):
        win[:-k] |= ch[k:]
    cand = np.nonzero(win & ((a == 0x08) | (a == 0x09)))[0]
    for q in cand.tolist():
        if q % 4 == 0 or q < 8 or q + 13 > len(src):
            continue
        if skip is not None and skip(q - 8, q + 8):
            continue            # 使わなくなった英語の文の所に新しく置いたもの（英語版とちがって当たり前）
        if bytes(d[q:q + 4]) == src[q:q + 4] or not ok(P(q)):
            continue
        var, var_prev = src[q + 1:q + 3], src[q - 7:q - 5]
        if var != var_prev or var[1] not in (0x40, 0x80) or not ok(P(q - 3)) or not ok(P(q + 5)):
            continue
        print('  ptr_audit_fix: スクリプトの 条件の表 %07X（%08X）を もどした' % (q, P(q)))
        d[q:q + 4] = src[q:q + 4]
        n += 1
    return n


SPECIES_INFO = 0x9C5278                 # gSpeciesInfo（0x108 バイトおき）
NUM_SPECIES = 0x625
GFX_FIELDS = {0x58: 0x800, 0x5C: 0x800, 0x60: 32, 0x64: 32, 0x68: 0x400,      # +場所: 大きさの 上限
              0x6C: 0x800, 0x70: 0x800, 0x74: 32, 0x78: 32, 0x7C: 0x400, 0x80: 32}


def restore_species_gfx(r):
    import numpy as np
    import bisect
    src, d = r.src, r.d
    w = np.frombuffer(src[:len(src) & ~3], dtype='<u4')
    targets = np.unique(w[(w >> 25) == 4] - R).tolist()      # 英語版で ポインタに 指される 所
    blobs = {}
    for sp in range(1, NUM_SPECIES + 1):
        b = SPECIES_INFO + 0x108 * sp
        for off, cap in GFX_FIELDS.items():
            p = struct.unpack_from('<I', src, b + off)[0]
            if R <= p < R + len(src):
                blobs[p - R] = max(blobs.get(p - R, 0), cap)
    n = 0
    for a, cap in sorted(blobs.items()):
        i = bisect.bisect_right(targets, a)
        e = min(a + cap, targets[i] if i < len(targets) else a + cap)
        k = a
        while k < e:
            if d[k] != src[k]:
                j = k
                while j < e and d[j] != src[j]:
                    j += 1
                print('  ptr_audit_fix: ポケモンの 絵・色 %07X の中 %07X〜%07X を もどした' % (a, k, j))
                d[k:j] = src[k:j]
                n += 1
                k = j
            else:
                k += 1
    return n


def patch(r, enc, alloc_raw, tw):
    n = 0
    skipped = []
    for slot, en, why in RESTORE:
        if struct.unpack_from('<I', r.src, slot)[0] != en:
            skipped.append((hex(slot), why))
            continue
        if bytes(r.d[slot:slot + 4]) != r.src[slot:slot + 4]:
            r.d[slot:slot + 4] = r.src[slot:slot + 4]
            n += 1
    n += restore_waves(r)
    n += restore_species_gfx(r)
    fl = getattr(tw, 'free', None)
    n += restore_script_tables(r, fl.inside if fl is not None and fl.total else None)
    if all(struct.unpack_from('<I', r.src, s)[0] == POWER_PLANT_EN for s in POWER_PLANT_SLOTS) \
            and bytes(r.src[POWER_PLANT_EN - R:POWER_PLANT_EN - R + 12]) == enc('Power Plant') + b'\xff':
        o = tw.alloc(enc('むじんはつでんしょ'))
        for s in POWER_PLANT_SLOTS:
            r.d[s:s + 4] = struct.pack('<I', R + o)
            n += 1
    else:
        skipped.append(('Power Plant', 'ちがう中身'))
    if skipped:
        print('ptr_audit_fix とばした', skipped)
    return n
