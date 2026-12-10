"""能力の画面（つよさをみる）・ボックスの つよさ・トレーナーカード・でんどういり の表示の直し。

  build.py から  summary_fixes.patch(r, enc, alloc_raw, tw)  で呼ぶ（かならず type_icons・more_gfx の あと。
  dex_fixes のすぐ後、ROM を書き出す前）。タイプの絵・ボックスの小さいまどは、その 2 つが作った絵
  （LZ77）を展開して、その上に直す。
英語版と同じ中身か（r.src）を確かめてから書く。ちがうときは書かずに知らせる（skipped）。
アドレスは Journey v1.0.4（roms/journey_v104.gba）のもの。
"""
import struct
import gfx_cache
from lz77 import compress
from summary_labels import glyph

R = 0x08000000


# ---------------------------------------------------------------- タイプの絵（能力の画面・ボックス）
TYPE_SUMMARY = 0xFA80E4          # Journey の能力の画面のタイプの絵（32x16 を 26 こ。左に印、右に 3 文字の英語）
#   v1.0.4 では 同じ絵（展開した中身も同じ）が 2 つある（v1.0.1 は 0xD19DEC の 1 つ）：
#     0xFA80E4 … 能力の画面（定数 0x272268・スプライトの表 0xFB0200、tag 0x7532）
#     0xFA0C94 … もう 1 つの画面（スプライトの表 0xFA0898、tag 0x7538）
#   両方を 同じ日本語の絵にする（展開した中身が同じなのを gfx_cache で確かめてから）
TYPE_ICON_COPIES = (0xFA80E4, 0xFA0C94)
TYPE_SIZE = 26 * 256
# 印をやめて、絵の はば いっぱい（30 ドット）に名前を書く（日本版の 第3世代と同じく 名前だけ）
TYPE_NAMES = ['？？？', 'ノーマル', 'かくとう', 'ひこう', 'どく', 'じめん', 'いわ', 'むし', 'ゴースト', 'はがね',
              '？？？', 'ほのお', 'みず', 'くさ', 'でんき', 'エスパー', 'こおり', 'ドラゴン', 'あく', 'フェアリー', 'ステラ']


def _lz77_dec(d, o):
    if d[o] != 0x10:
        return None
    n = d[o + 1] | d[o + 2] << 8 | d[o + 3] << 16
    out = bytearray()
    i = o + 4
    while len(out) < n:
        f = d[i]
        i += 1
        for b in range(8):
            if len(out) >= n:
                break
            if f & (0x80 >> b):
                x = d[i] << 8 | d[i + 1]
                i += 2
                disp = (x & 0xFFF) + 1
                for _ in range((x >> 12) + 3):
                    out.append(out[-disp])
            else:
                out.append(d[i])
                i += 1
    return bytes(out)


def _unpack(buf, k):
    px = [[0] * 32 for _ in range(16)]
    for t in range(8):
        tx, ty = t % 4, t // 4
        for y in range(8):
            for x in range(8):
                b = buf[k * 256 + t * 32 + y * 4 + x // 2]
                px[ty * 8 + y][tx * 8 + x] = (b >> 4) if x & 1 else b & 15
    return px


def _pack(px):
    out = bytearray()
    for t in range(8):
        tx, ty = t % 4, t // 4
        for y in range(8):
            for x in range(0, 8, 2):
                out.append(px[ty * 8 + y][tx * 8 + x] | (px[ty * 8 + y][tx * 8 + x + 1] << 4))
    return bytes(out)


def _ink(g):
    """字の絵の 左右の はし（字の色 1 の所）"""
    cols = [x for x in range(8) if any(g[y][x] == 1 for y in range(16))]
    return (min(cols), max(cols)) if cols else (0, 3)


def _type_badge(d, px, codes):
    light, dark = px[3][0], px[3][31]
    for y in range(16):
        for x in range(32):
            if px[y][x]:
                px[y][x] = light
    gl = [glyph(d, c) for c in codes]
    ink = [_ink(g) for g in gl]
    # 字の間 2 → 1 ドット（はば 30）→ 1 ドット（はば 32 いっぱい）→ 0 の順に入るものをえらぶ
    for gap, x0, x1 in ((2, 1, 30), (1, 1, 30), (1, 0, 31), (0, 1, 30)):
        w = x1 - x0 + 1
        tot = sum(b - a + 1 for a, b in ink) + gap * (len(ink) - 1)
        if tot + 1 <= w:          # +1 は さいごの字の かげ
            break
    x = x0 + (w - tot - 1) // 2
    for g, (a, b) in zip(gl, ink):
        for gy in range(16):
            for gx in range(8):
                v = g[gy][gx]
                xx = x + gx - a
                if not v or not (0 <= xx < 32) or px[gy][xx] == 0:
                    continue
                if v == 1:
                    px[gy][xx] = 0xF
                elif px[gy][xx] != 0xF:
                    px[gy][xx] = dark
        x += b - a + 1 + gap


def type_icon_slots(src):
    """TYPE_ICON_COPIES のどれかを指す 4 バイトそろえの場所（英語版で）。(場所, 元の絵) のリスト"""
    out = []
    for a in TYPE_ICON_COPIES:
        old = struct.pack('<I', R + a)
        i = src.find(old)
        while i >= 0:
            if i % 4 == 0:
                out.append((i, a))
            i = src.find(old, i + 1)
    return out


def patch_type_icons(r, enc, alloc_raw, tw, skipped):
    buf = gfx_cache.get(TYPE_SUMMARY, TYPE_SIZE)
    if any(gfx_cache.get(a, TYPE_SIZE) != buf for a in TYPE_ICON_COPIES):
        skipped.append('type icons: 2 つの絵の中身がちがう')
        return 0
    out = bytearray(buf)
    for k in range(21):
        px = _unpack(buf, k)
        _type_badge(r.d, px, enc(TYPE_NAMES[k]))
        out[k * 256:(k + 1) * 256] = _pack(px)
    slots = type_icon_slots(r.src)
    if not slots:
        skipped.append('type icons: no slot')
        return 0
    # コンテストの絵（21〜25）は type_icons が日本語にしたものを そのまま使う（今 指している LZ77 の絵から取る）
    for s, a in slots:
        cur = struct.unpack_from('<I', r.d, s)[0] - R
        if cur != a:
            now = _lz77_dec(r.d, cur)
            if now and len(now) >= TYPE_SIZE:
                out[21 * 256:] = now[21 * 256:TYPE_SIZE]
                break
    z = alloc_raw(tw, compress(bytes(out)))
    for s, a in slots:
        r.put(s, struct.pack('<I', R + z))
    return len(slots)


# ---------------------------------------------------------------- BG の絵の見出し（今の絵に足して直す）
def _slots(src, addr):
    out = []
    old = struct.pack('<I', R + addr)
    i = src.find(old)
    while i >= 0:
        if i % 4 == 0:
            out.append(i)
        i = src.find(old, i + 1)
    return out


def _current(r, addr, size):
    """英語版で addr を指していた所が 今 指している絵（ほかの直しで LZ77 になっていれば それを展開）"""
    sl = _slots(r.src, addr)
    cur = struct.unpack_from('<I', r.d, sl[0])[0] - R if sl else addr
    if cur != addr:
        b = _lz77_dec(r.d, cur)
        if b and len(b) >= size:
            return sl, bytearray(b[:size])
    return sl, bytearray(gfx_cache.get(addr, size))


def _bg_size(d, src, tilemap=False):
    h = struct.unpack_from('<I', d, src)[0]
    if h & 0xF == 0:
        return h >> 8
    return ((h >> 4) & 0x3FFF) * (1 if tilemap else 4)


def _orient(P, e):
    if e & 0x400:
        P = [row[::-1] for row in P]
    if e & 0x800:
        P = P[::-1]
    return P


def _tile_px(ts, t):
    return [[(ts[t * 32 + y * 4 + x // 2] >> (4 * (x & 1))) & 15 for x in range(8)] for y in range(8)]


def _tile_bytes(P):
    out = bytearray()
    for y in range(8):
        for x in range(0, 8, 2):
            out.append(P[y][x] | (P[y][x + 1] << 4))
    return bytes(out)


def _bg_edit(r, alloc_raw, tw, tsrc, msrc, regions, fn, skipped):
    """BG（字の絵 tsrc・配置図 msrc）の regions（(列, 行, 列の数, 行の数)）を fn(px) で書きかえる。
    かわった 8x8 は、だれも使っていない 何もない字の絵に入れて、そこだけ配置図をかえる"""
    tsl, ts = _current(r, tsrc, _bg_size(r.src, tsrc))
    msl, mp = _current(r, msrc, _bg_size(r.src, msrc, True))
    if not tsl or not msl:
        skipped.append('%07X slot' % tsrc)
        return 0
    newpos = {}               # 配置図の場所 → (新しい絵（向きを元にもどしたもの）, エントリ)
    for c0, r0, cols, rows in regions:
        px = [[0] * (cols * 8) for _ in range(rows * 8)]
        for rr in range(rows):
            for cc in range(cols):
                e = struct.unpack_from('<H', mp, 2 * ((r0 + rr) * 32 + c0 + cc))[0]
                P = _orient(_tile_px(ts, e & 0x3FF), e)
                for y in range(8):
                    px[rr * 8 + y][cc * 8:cc * 8 + 8] = P[y]
        fn(px)
        for rr in range(rows):
            for cc in range(cols):
                pos = (r0 + rr) * 32 + c0 + cc
                e = struct.unpack_from('<H', mp, 2 * pos)[0]
                P = [row[cc * 8:cc * 8 + 8] for row in px[rr * 8:rr * 8 + 8]]
                newpos[pos] = (_tile_bytes(_orient(P, e)), e)
    nt = len(ts) // 32
    tile = lambda t: bytes(ts[t * 32:t * 32 + 32])
    # 同じ中身の字の絵が 2 つあれば 1 つにまとめて、あける
    first = {}
    for t in range(nt):
        if tile(t) in first and any(tile(t)):
            k = first[tile(t)]
            for i in range(len(mp) // 2):
                e = struct.unpack_from('<H', mp, 2 * i)[0]
                if e & 0x3FF == t:
                    struct.pack_into('<H', mp, 2 * i, (e & 0xFC00) | k)
                    if i in newpos:
                        newpos[i] = (newpos[i][0], (e & 0xFC00) | k)
            ts[t * 32:t * 32 + 32] = bytes(32)
        else:
            first.setdefault(tile(t), t)
    changed = {pos for pos, (bs, e) in newpos.items() if bs != tile(e & 0x3FF)}
    uses = {}
    for i in range(len(mp) // 2):
        uses.setdefault(struct.unpack_from('<H', mp, 2 * i)[0] & 0x3FF, set()).add(i)
    # 使う所が全部かわる字の絵は あく（0 番は除く）。それ以外は そのまま残るので、同じ絵なら それを使う
    free = [t for t in range(1, nt) if t not in uses and not any(tile(t))]
    free += [t for t in range(1, nt) if t in uses and uses[t] <= changed]
    keep = {}
    for t in range(nt):
        if t in uses and not uses[t] <= changed:
            keep.setdefault(tile(t), t)
    newtiles = {}
    for pos in sorted(changed):
        bs, e = newpos[pos]
        P = _orient([[(bs[y * 4 + x // 2] >> (4 * (x & 1))) & 15 for x in range(8)] for y in range(8)], e)
        hit = None
        for f in range(4):                      # 向き f（左右・上下の反転）で同じ絵が残っていれば それを使う
            q = _tile_bytes(_orient(P, f << 10))
            if q in keep:
                hit = (keep[q], f)
                break
        if hit:
            struct.pack_into('<H', mp, 2 * pos, (e & 0xF000) | (hit[1] << 10) | hit[0])
            continue
        if bs in keep:
            k = keep[bs]
        elif bs in newtiles:
            k = newtiles[bs]
        else:
            if not free:
                skipped.append('%07X: あいている字の絵が足りない' % tsrc)
                return 0
            k = free.pop(0)
            newtiles[bs] = k
        struct.pack_into('<H', mp, 2 * pos, (e & 0xFC00) | k)
    for bs, k in newtiles.items():
        ts[k * 32:k * 32 + 32] = bs
    zt = alloc_raw(tw, compress(bytes(ts)))
    zm = alloc_raw(tw, compress(bytes(mp)))
    for s in tsl:
        r.put(s, struct.pack('<I', R + zt))
    for s in msl:
        r.put(s, struct.pack('<I', R + zm))
    return len(tsl) + len(msl)


def _draw_prop(d, codes, px, x0, x1, ytop, fg, shadow, gaps=(2, 1, 0)):
    """codes を x0..x1 の真ん中に、字の はばに合わせて（字の間 gaps のうち入るもの）描く"""
    gl = [glyph(d, c) for c in codes]
    ink = [_ink(g) for g in gl]
    w = x1 - x0 + 1
    for gap in gaps:
        tot = sum(b - a + 1 for a, b in ink) + gap * (len(ink) - 1)
        if tot + 1 <= w:
            break
    x = x0 + (w - tot - 1) // 2
    for g, (a, b) in zip(gl, ink):
        for gy in range(16):
            y = gy + ytop
            if not (0 <= y < len(px)):
                continue
            for gx in range(8):
                v = g[gy][gx]
                xx = x + gx - a
                if not v or not (x0 <= xx <= x1):
                    continue
                if v == 1:
                    px[y][xx] = fg
                elif shadow is not None and px[y][xx] != fg:
                    px[y][xx] = shadow
        x += b - a + 1 + gap


POP_TILES, POP_MAP = 0xFAF57C, 0xFAF420        # ボックスの START の小さいまど（more_gfx と同じ。指すのは 0x26460C・0x264610）
SPA, SPD = 'とくこう', 'とくぼう'


def patch_box_popup(r, enc, alloc_raw, tw, skipped):
    """more_gfx が英語のまま残した SpA・SpD を日本語にする（こう・ぼう・すば と同じ札。地 5、字 A、かげ 7）。
    px は まどの 17 列目から。SpA は右の列の 2 段目（52〜75, 20〜34）、SpD は左の列の 3 段目（0〜23, 36〜50）"""
    cells = [(52, 75, 20, 34, SPA), (0, 23, 36, 50, SPD)]

    def fn(px):
        for x0, x1, y0, y1, word in cells:
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    if px[y][x] in (0xA, 7):
                        px[y][x] = 5
            _draw_prop(r.d, list(enc(word)), px, x0, x1, y0, 0xA, 7)
    return _bg_edit(r, alloc_raw, tw, POP_TILES, POP_MAP, [(0, 27, 13, 12), (17, 47, 13, 12)], fn, skipped)


# ---------------------------------------------------------------- トレーナーカードの じかん
#   v1.0.4 の 0x827FC50 の関数。時間を ConvertIntToDecimalStringN（0x823FA4C）で gStringVar4（r5）にして、
#   0x827FD30〜 で AddTextPrinterParameterized3（0x81B0220）の引数を そろえる：
#     str r3,[sp,#4]（r3 = r11 = -1）; ldr r3,[pc,#0x11c]（0x827FE50 の 文字の色の表 0x91CB0E8）; ands r2,r4 ; str r3,[sp]
TC_HOOK = 0x27FD30
TC_EN = bytes.fromhex('0193474b22400093')
TC_COLOR_LIT = 0x0827FE50              # もとの ldr r3,[pc,#0x11c] が読む所


def patch_trainer_card_time(r, skipped):
    """トレーナーカードの「2:01」。時間は ConvertIntToDecimalStringN(gStringVar4, 時間, 右寄せ, 3) で
    「  2」にしてから x に描き、「:」を x+18 に描く（英語の字は 1 字 6 ドット）。日本語では右寄せの空白が
    8 ドットなので、数字が右へずれて「:」と重なっていた（「317」に見える）。
    描く前（0x27FD30）に、頭の空白を消して、その数 × 6 ドット 右から描く（「:」と分の位置はそのまま）。
    入口の飛び先は r3 を こわすので、もとの str r3,[sp,#4] は r11（同じ値）から する。r5 = gStringVar4、
    r6 は このあと「分」の x に使うので さわらない。戻るのは 0x27FD38（movs r1,#1）"""
    if bytes(r.src[TC_HOOK:TC_HOOK + 8]) != TC_EN or bytes(r.d[TC_HOOK:TC_HOOK + 8]) != TC_EN:
        skipped.append('%07X trainer card time' % TC_HOOK)
        return 0
    r.hook(TC_HOOK, TC_EN, '''
        mov r3, r11                 @ もとの str r3,[sp,#4]
        str r3, [sp, #4]
        ldr r3, =0x%X         @ もとの ldr r3,[pc,#0x11c] の値（文字の色の表）
        ldr r3, [r3]
        str r3, [sp]
        movs r2, #0                 @ 頭の空白の数（r5 = gStringVar4）
    1:
        ldrb r3, [r5, r2]
        cmp r3, #0
        bne 2f
        adds r2, #1
        b 1b
    2:
        cmp r2, #0
        beq 4f
        movs r0, #0                 @ 空白のぶん 前へつめる（FF まで）
    3:
        adds r1, r0, r2
        ldrb r3, [r5, r1]
        strb r3, [r5, r0]
        adds r0, #1
        cmp r3, #0xFF
        bne 3b
    4:
        lsls r3, r2, #1             @ x = (r4 + 6 × 空白の数) & 0xFF
        adds r2, r2, r3
        lsls r2, r2, #1
        adds r2, r2, r4
        lsls r2, r2, #24
        lsrs r2, r2, #24
        ldr r3, =RET
        bx r3
        .ltorg
    ''' % TC_COLOR_LIT)
    return 1


def patch(r, enc, alloc_raw, tw):
    src = r.src
    n = 0
    skipped = []

    def inplace(off, en, jp):
        """off の英語の文（FF まで）を、同じ場所に日本語で書く"""
        nonlocal n
        e, j = enc(en), enc(jp)
        if bytes(src[off:off + len(e) + 1]) != e + b'\xff' or len(j) > len(e):
            skipped.append('%07X %s' % (off, en))
            return
        r.put(off, j + b'\xff')
        n += 1

    # --- 1. 能力の画面の トレーナーメモ（0x826B858 の関数が 文を えらんで {F7 xx} をうめる）
    #   F7 00＝青い字、F7 01＝もとの色、F7 02＝せいかく、F7 03＝レベル、F7 04＝場所。
    #   ファイアレッド 日本版の「がんばりや せいかく」「Lv.5のとき ○○で であった」に合わせる
    #   （v1.0.4 では どの文も 0x826B9A8〜0x826B9F0 の定数 1 か所ずつから指される。同じ場所に書く）
    inplace(0xFAFDFC, '{F7 00}{F7 02}{F7 01}{F7 05} by nature', '{F7 00}{F7 02}{F7 01}{F7 05} せいかく')
    #   字は FONT 2（日本語は 1 字 10 ドット）、まどの はばは 143 ドットくらい。場所の名前は長いと 9 字
    #   （「チャンピオンロードで であった」は 150 で入らない）ので、場所を 1 行目に、レベルと「であった」を 2 行目に
    inplace(0xFAFD60, 'Met when it was {F9 05}. {F7 01}{F7 03}{F7 01}\\nLocation: {F7 00}{F7 04}{F7 01}',
            '{F7 00}{F7 04}{F7 01}で\\n{F9 05}{F7 01}{F7 03}{F7 01}のとき であった')
    inplace(0xFAFD44, 'Met somewhere at {F9 05}. {F7 01}{F7 03}{F7 01}',
            'どこかで\\n{F9 05}{F7 01}{F7 03}{F7 01}のとき であった')
    inplace(0xFAFD8C, 'Met in a fateful encounter\\nat {F9 05}. {F7 01}{F7 03}{F7 01}',
            '{F9 05}{F7 01}{F7 03}{F7 01}のとき\\nうんめいてきに であった')
    inplace(0xFAFDC8, 'Seems to have met at {F9 05}. {F7 01}{F7 03}{F7 01}\\nLocation: {F7 00}{F7 04}{F7 01}',
            '{F7 00}{F7 04}{F7 01}で\\n{F9 05}{F7 01}{F7 03}{F7 01}のとき であったようだ')
    inplace(0xFAFD1C, 'Hatched from an egg\\nLocation: {F7 00}{F7 04}{F7 01}',
            '{F7 00}{F7 04}{F7 01}で\\nタマゴから かえった')

    # --- 2. タイプの絵（能力の画面・ボックスの つよさ）
    n += patch_type_icons(r, enc, alloc_raw, tw, skipped)

    # --- 3. ボックスの START の小さいまどの SpA・SpD
    n += patch_box_popup(r, enc, alloc_raw, tw, skipped)

    # --- 4. トレーナーカードの じかん の「:」
    n += patch_trainer_card_time(r, skipped)

    # --- 5. でんどういり の さいごの まど
    #   v1.0.4 では 同じ中身の文は 1 つにまとめられ、プログラムの定数から直に指される。どれも でんどういり の
    #   2 つの関数（0x8181E..・0x81839..、ポケモンごとの所は 0x818224x・0x8183D4x）だけが使うのを確かめた：
    #     「Name」0xFA780C ← 0x181F54・0x1839F8
    #     「IDNo.」0xFA7804 ← 0x181F60・0x183A04・0x182248・0x183D44（ポケモンごとの「IDNo.00772」も同じ文）
    #     「Time」0xFA7A64 ← 0x181F68・0x183A0C（トレーナーカードの Time は べつの所）
    #   ファイアレッド 日本版の「なまえ」「IDNo．」（．は 0xB8。0xAD だと 後が数字でないので「。」になる）・「プレイじかん」
    HOF = {0xFA780C: (0x181F54, 0x1839F8), 0xFA7804: (0x181F60, 0x183A04, 0x182248, 0x183D44),
           0xFA7A64: (0x181F68, 0x183A0C)}

    def hof_refs_ok(off):
        p = struct.pack('<I', R + off)
        found = set()
        i = src.find(p)
        while i >= 0:
            found.add(i)
            i = src.find(p, i + 1)
        return found == set(HOF[off])

    for off, en, jp in ((0xFA780C, 'Name', 'なまえ'), (0xFA7804, 'IDNo.', 'IDNo{B8}')):
        if hof_refs_ok(off):
            inplace(off, en, jp)
        else:
            skipped.append('%07X %s refs' % (off, en))
    #   「Time」のあと（0xFA7A69〜0xFA7A6B）は次の文（4 バイトそろえ）までの すきま（00）なので、そこまで使う
    if bytes(src[0xFA7A64:0xFA7A6C]) == enc('Time') + b'\xff\x00\x00\x00' and hof_refs_ok(0xFA7A64):
        #   名前の辞書の「Time → じかん」が先に書いていることがある（どちらでもよい）
        cur = bytes(r.d[0xFA7A64:0xFA7A6C])
        if cur not in (enc('Time') + b'\xff\x00\x00\x00', enc('じかん') + b'\xff' + b'\x00' * 4,
                       enc('じかん') + b'\xff' + bytes(src[0xFA7A68:0xFA7A6C])):
            raise SystemExit('ちがう中身 0FA7A64: %s' % cur.hex())
        r.put(0xFA7A64, enc('プレイじかん') + b'\xff')
        n += 1
    else:
        skipped.append('FA7A64 Time')

    if skipped:
        print('summary_fixes: 英語版とちがうので書かなかった:', skipped)
    return n
