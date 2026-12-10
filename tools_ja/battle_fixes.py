"""たたかいの 2 つの直し（build.py から patch(r, enc, alloc_raw, tw) を呼ぶ）。Journey v1.0.4 用

A. わざを えらぶ画面の「こうかの しるし」（◎ ○ △ ×）が出ない
   Journey はわざの名前と PP のあいだに、0x5281B0 からの文字列（4 バイトずつ、6 こ）
   F9 1A・F9 19・F9 17・F9 16・F9 15・F9 18 を書いている（0x528198 の表から指される）。
   F9 xx は「特別な記号」（字の番号 0x100+xx）。日本語化では RenderText（0x27448C）の入口のフックが
   japanese の bit を立てるので、日本語フォントの 0x115〜0x11A（中身がない字）で描かれて何も見えなかった。
   → RenderText の入口のフックの飛び先（0x274490 の .word）を新しいプログラムにして、
     次の字が F9 15〜F9 1A のときだけ japanese の bit を下ろして英語フォントの記号で描く。
     それ以外のときは、これまでのフック（build.py の patch_japanese_font）へそのまま進む。
     （◎○△× は日本の本家の書き方と同じ記号なので、字の絵はそのまま使う。位置も英語版と同じ）

B. トレーナーの ポケモンの 性格値（性別・せいかく・とくせい）が英語版とちがう
   v1.0.4 でも、トレーナーの ポケモンを作るときの乱数の種は トレーナーの構造体（52 バイト、
   +0x20 に名前 11 バイト）の CRC32 で、名前が種に入っている：
     0x288A40（0x288B6C から呼ばれる。CreateNPCTrainerParty の 0xBF6B2・0xBF9AA から）
         seed = Crc32B(trainer, 52) ^ プレイヤーの ID → LocalRandomSeed（0x20E930）
     0x288BD0（0xA3118・0xA3250・0xA329A から。パートナーなど）
         seed = Crc32B(trainer, 52)                    → LocalRandomSeed
   （Crc32B は 0x20EEA0。0x192ABC の かけ算の ハッシュは トレーナーと関係ない別の物）
   日本語化で名前（と FF のうめ方）が変わると CRC が変わり、性格値がずれる。
   → 2 か所の Crc32B の呼び出しの すぐ後で、英語版の構造体の CRC との差（XOR）を足す。
     CRC は同じ長さなら XOR の差がそのまま使えるので、seed は英語版とまったく同じになる。
     差は build の時に表ごとに求めて置く（名前が変わっていない表は置かない）：
       Journey のトレーナー 0x543F1C（300 人）、FR のトレーナー 0x58F66C（674 人）、
       パートナー 0x5327B0（0x68 バイトおき 2 人 ＝ 52 バイトおき 4 つ）、0x5B03E4（1 人）

build.py では、トレーナーの名前を書きかえた後（patch_trainer_names の後）、最後の方で
    import battle_fixes
    print('たたかいの直し %s' % (battle_fixes.patch(r, enc, alloc_raw, tw),))
と呼ぶ（script_guard の後、ファイルに書く直前がいちばん安全）。
"""
import struct, zlib
from asm import assemble

R = 0x08000000

# ---- A ----
RENDER_TEXT = 0x27448C          # RenderText の入口（build.py の patch_japanese_font がフックしている）
MARKS = 0x5281B0                # F9 1A / F9 19 / F9 17 / F9 16 / F9 15 / F9 18（4 バイトずつ）


def _bl_target(src, at):
    h1, h2 = struct.unpack_from('<HH', src, at)
    assert h1 >> 11 == 0b11110 and h2 >> 11 == 0b11111, '%X は bl でない' % at
    off = ((h1 & 0x7FF) << 12) | ((h2 & 0x7FF) << 1)
    if off & 0x400000:
        off -= 0x800000
    return at + 4 + off


def patch_marks(r):
    hook = bytes(r.d[RENDER_TEXT:RENDER_TEXT + 4])
    if hook != bytes.fromhex('004b1847'):
        raise SystemExit('battle_fixes: RenderText のフックがない（patch_japanese_font の後に呼ぶ）')
    old = struct.unpack_from('<I', r.d, RENDER_TEXT + 4)[0]
    marks = set()
    for i in range(6):
        b = bytes(r.src[MARKS + 4 * i:MARKS + 4 * i + 4])
        if b[0] != 0xF9 or b[2:] != b'\xff\x00':
            raise SystemExit('battle_fixes: こうかの しるしの文字列がちがう %X' % (MARKS + 4 * i))
        marks.add(b[1])
    if marks != set(range(0x15, 0x1B)):
        raise SystemExit('battle_fixes: こうかの しるしの字がちがう %s' % sorted(marks))
    # RenderText のもとの最初の 4 命令（英語版のバイトをそのまま。push と mov だけ）をして
    # japanese の bit（+0x23 の bit5）を下ろし、もとの RenderText の続き（入口＋8）へ
    first = bytes(r.src[RENDER_TEXT:RENDER_TEXT + 8])
    if first[:2] != b'\xf0\xb5':
        raise SystemExit('battle_fixes: RenderText の入口がちがう %s' % first.hex())
    for k in range(2, 8, 2):            # mov rH, rH（0x46xx）だけ
        if first[k + 1] != 0x46:
            raise SystemExit('battle_fixes: RenderText の入口がちがう %s' % first.hex())
    shorts = ', '.join('0x%04X' % struct.unpack_from('<H', first, k)[0] for k in range(0, 8, 2))
    stub = r.add_code('''
        ldr r3, [r0]
        ldrb r2, [r3]
        cmp r2, #0xF9
        bne 9f
        ldrb r2, [r3, #1]
        cmp r2, #0x15
        blo 9f
        cmp r2, #0x1A
        bhi 9f
        .short %s
        movs r2, #0x23
        ldrb r1, [r0, r2]
        movs r3, #0x20
        bics r1, r3
        strb r1, [r0, r2]
        ldr r3, =0x%X
        bx r3
    9:
        ldr r3, =0x%X
        bx r3
        .ltorg
    ''' % (shorts, R + RENDER_TEXT + 8 + 1, old))
    r.put(RENDER_TEXT + 4, struct.pack('<I', R + 1 + stub))
    return stub


# ---- B ----
# (場所, 52 バイトの数)。名前が日本語化で変わった表だけ差の表を置く
TRAINER_TABLES = ((0x543F1C, 300), (0x58F66C, 674), (0x5327B0, 4), (0x5B03E4, 1))
TR_SIZE = 52
CRC32B = 0x20EEA0               # Crc32B(data, size)（最後の ~ をした値を返す）
P1 = 0x288A44                   # 0x288A40 の中：movs r0,r1 ; movs r1,#0x34 ; bl Crc32B（r1 ＝ トレーナー）
P1_EN = bytes.fromhex('0800342186f72afa')
P2 = 0x288C10                   # 0x288BD0 の中：movs r0,r5 ; bl Crc32B ; movs r3,#1（r5 ＝ トレーナー、r1 ＝ 0x34）
P2_EN = bytes.fromhex('280086f745f90123')
P2_PRE = (0x288C0C, bytes.fromhex('3421'))     # movs r1,#0x34


def crc_raw(b):
    """ゲームの Crc32B のループの後の値（最後の ~ をする前）"""
    return zlib.crc32(b) ^ 0xFFFFFFFF


def patch_trainer_seed(r, alloc_raw, tw):
    for off, exp in ((P1, P1_EN), (P2, P2_EN), P2_PRE):
        if bytes(r.src[off:off + len(exp)]) != exp or bytes(r.d[off:off + len(exp)]) != exp:
            raise SystemExit('battle_fixes: トレーナーの乱数の種のプログラムがちがう %X' % off)
    if _bl_target(r.src, P1 + 4) != CRC32B or _bl_target(r.src, P2 + 2) != CRC32B:
        raise SystemExit('battle_fixes: Crc32B の場所がちがう')
    # 表の頭が英語版のトレーナーか（Journey の 1 番 Conner・FR の 1 番 Ben）
    from charmap import enc
    for base, i, name in ((0x543F1C, 1, 'Conner'), (0x58F66C, 1, 'Ben')):
        a = base + TR_SIZE * i + 0x20
        if bytes(r.src[a:a + len(enc(name)) + 1]) != enc(name) + b'\xff':
            raise SystemExit('battle_fixes: トレーナーの表の場所がちがう %X' % base)
    tabs, changed, cache = [], 0, {}
    for base, n in TRAINER_TABLES:
        out = bytearray()
        for i in range(n):
            a = base + TR_SIZE * i
            dlt = crc_raw(bytes(r.src[a:a + TR_SIZE])) ^ crc_raw(bytes(r.d[a:a + TR_SIZE]))
            changed += dlt != 0
            out += struct.pack('<I', dlt)
        if not any(out):
            continue
        out = bytes(out)
        if out not in cache:
            cache[out] = alloc_raw(tw, out)
        tabs.append((base, n, cache[out]))
    if not tabs:
        return 0
    desc = alloc_raw(tw, b''.join(struct.pack('<III', R + b, n, R + t) for b, n, t in tabs))
    # fix: r0 ＝ CRC、r1 ＝ トレーナーの構造体 → r0 ＝ CRC ^ 差。r4〜r7 はそのまま
    # 0xC4EC4EC5 は 13 の逆数（mod 2^32）：(off/4)*inv が n より小さいのは off が 52 の倍数のときだけ
    fix = r.add_code('''
        push {r4, r5, r6, lr}
        ldr r6, =0x%X
        movs r5, #%d
    1:
        lsls r2, r1, #7
        lsrs r2, r2, #7
        ldr r4, [r6]
        lsls r4, r4, #7
        lsrs r4, r4, #7
        subs r2, r2, r4
        lsls r4, r2, #30
        bne 2f
        lsrs r2, r2, #2
        ldr r4, =0xC4EC4EC5
        muls r2, r4, r2
        ldr r4, [r6, #4]
        cmp r2, r4
        bhs 2f
        ldr r4, [r6, #8]
        lsls r2, r2, #2
        ldr r2, [r4, r2]
        eors r0, r2
        b 3f
    2:
        adds r6, #12
        subs r5, #1
        bne 1b
    3:
        pop {r4, r5, r6}
        pop {r1}
        bx r1
        .ltorg
    ''' % (R + desc, len(tabs)))
    # 0x288A40 の中：r4 ＝ 出す所、r1 ＝ トレーナー。Crc32B の後で差を足し、0x288A4C（ldr r3,=gSaveBlock2Ptr）へ
    p1 = r.add_code('''
        push {r1}
        movs r0, r1
        movs r1, #0x34
        ldr r3, =0x%X
        bl 9f
        pop {r1}
        ldr r3, =0x%X
        bl 9f
        ldr r3, =0x%X
        bx r3
    9:
        bx r3
        .ltorg
    ''' % (R + CRC32B + 1, R + fix + 1, R + P1 + 8 + 1))
    # 0x288BD0 の中：r5 ＝ トレーナー、r1 ＝ 0x34。0x288C18（mov r5,sp）へ。r2 はこの後で使われない
    p2 = r.add_code('''
        movs r0, r5
        ldr r3, =0x%X
        bl 9f
        movs r1, r5
        ldr r3, =0x%X
        bl 9f
        movs r3, #1
        ldr r2, =0x%X
        bx r2
    9:
        bx r3
        .ltorg
    ''' % (R + CRC32B + 1, R + fix + 1, R + P2 + 8 + 1))
    r.put(P1, assemble('ldr r3, [pc, #0]\nbx r3\n.word 0x%X' % (R + 1 + p1), P1), P1_EN)
    r.put(P2, assemble('ldr r3, [pc, #0]\nbx r3\n.word 0x%X' % (R + 1 + p2), P2), P2_EN)
    return changed


def patch(r, enc, alloc_raw, tw):
    patch_marks(r)
    return {'こうかの しるし': 1, '性格値を英語版と同じにしたトレーナー': patch_trainer_seed(r, alloc_raw, tw)}
