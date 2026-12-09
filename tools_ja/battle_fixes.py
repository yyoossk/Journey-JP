"""たたかいの 2 つの直し（build.py から patch(r, enc, alloc_raw, tw) を呼ぶ）

A. わざを えらぶ画面の「こうかの しるし」（◎ ○ △ ×）が出ない
   Journey はわざの名前と PP のあいだに、0xC2C764 からの文字列
   F9 15（◎ ばつぐん）・F9 18（○ ふつう）・F9 16（△ いまひとつ）・F9 1A・F9 17（× こうかなし）を書いている。
   F9 xx は「特別な記号」（字の番号 0x100+xx）。日本語化では RenderText（0x2B010C）の入口のフックが
   japanese の bit を立てるので、日本語フォントの 0x115〜0x11A（中身がない字）で描かれて何も見えなかった。
   → RenderText の入口のフックの飛び先（0x2B0110 の .word）を新しいプログラムにして、
     次の字が F9 15〜F9 1A のときだけ japanese の bit を下ろして英語フォントの記号で描く。
     それ以外のときは、これまでのフック（build.py の patch_japanese_font）へそのまま進む。
     （◎○△× は日本の本家の書き方と同じ記号なので、字の絵はそのまま使う。位置も英語版と同じ）

B. トレーナーの ポケモンの 性格値（性別・せいかく・とくせい）が英語版とちがう
   CreateNPCTrainerParty（0x0E2???、expansion の CreateNPCTrainerPartyFromTrainer）は
     seed = ~(Crc32(trainer 構造体 52 バイト) ^ プレイヤーの ID)  （0x0E2866〜0x0E289C）
   を LocalRandomSeed（SFC32）に入れ、ポケモンごとの性格値をその乱数（0x2C1BCC）で作る。
   構造体の +0x20 にトレーナーの名前（11 バイト）があり、日本語化で名前（と FF のうめ方）が
   変わったので CRC が変わり、性格値がずれた。
   → CRC の計算のすぐ後（0x0E2890）で、英語版の構造体の CRC との差（XOR）を足す。
     差は build の時に表（Journey の表 0xC41920 の 300 人、FR の表 0xB6554C の 674 人）ごとに求めて置く。
     CRC は同じ長さなら XOR の差がそのまま使えるので、seed は英語版とまったく同じになる。
   ※ 0x0BDD3E にも CRC の計算があるが、FR の表の 0 番（名前なし。日本語化で変わらない）だけなので直さない。

build.py では、トレーナーの名前を書きかえた後（patch_trainer_names の後）、最後の方で
    import battle_fixes
    print('たたかいの直し %s' % (battle_fixes.patch(r, enc, alloc_raw, tw),))
と呼ぶ（script_guard の後、ファイルに書く直前がいちばん安全）。
"""
import struct, zlib
from asm import assemble

# ---- A ----
RENDER_TEXT = 0x2B010C          # RenderText の入口（build.py の patch_japanese_font がフックしている）
MARKS = 0xC2C764                # F9 15 FF 00 / F9 18 / F9 16 / F9 1A / F9 17


def patch_marks(r):
    hook = bytes(r.d[RENDER_TEXT:RENDER_TEXT + 4])
    if hook != bytes.fromhex('004b1847'):
        raise SystemExit('battle_fixes: RenderText のフックがない（patch_japanese_font の後に呼ぶ）')
    old = struct.unpack_from('<I', r.d, RENDER_TEXT + 4)[0]
    for i, c in enumerate((0x15, 0x18, 0x16, 0x1A, 0x17)):
        if bytes(r.d[MARKS + 4 * i:MARKS + 4 * i + 3]) != bytes([0xF9, c, 0xFF]):
            raise SystemExit('battle_fixes: こうかの しるしの文字列がちがう %X' % (MARKS + 4 * i))
    # RenderText のもとの最初の 4 命令（push {r4-r7,lr}; mov r5,r8; mov lr,r11; mov r7,r10）をして
    # japanese の bit（+0x23 の bit5）を下ろし、もとの RenderText の続き（0x2B0114）へ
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
        push {r4, r5, r6, r7, lr}
        mov r5, r8
        mov lr, r11
        mov r7, r10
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
    ''' % (0x08000000 + RENDER_TEXT + 8 + 1, old))
    r.put(RENDER_TEXT + 4, struct.pack('<I', 0x08000001 + stub))
    return stub


# ---- B ----
TRAINER_TABLES = ((0xC41920, 300), (0xB6554C, 674))   # struct Trainer（52 バイト、名前は +0x20）
TR_SIZE = 52
SEED_HOOK = 0x0E2890


def crc_raw(b):
    """ゲームの Crc32B のループの後の値（最後の ~ をする前）"""
    return zlib.crc32(b) ^ 0xFFFFFFFF


def patch_trainer_seed(r, alloc_raw, tw):
    # 0x0E288E: ldr r2,=gSaveBlock2Ptr / 0x0E2890: ldr r2,[r2]; ldrh r1,[r2,#0xa]; ldrh r2,[r2,#0xc]; lsls r2,#16
    expect = bytes.fromhex('1268518992891204')
    if bytes(r.d[SEED_HOOK:SEED_HOOK + 8]) != expect or bytes(r.src[SEED_HOOK:SEED_HOOK + 8]) != expect:
        raise SystemExit('battle_fixes: CreateNPCTrainerParty の中身がちがう')
    tabs, changed = [], 0
    for base, n in TRAINER_TABLES:
        out = bytearray()
        for i in range(n):
            a = base + TR_SIZE * i
            dlt = crc_raw(bytes(r.src[a:a + TR_SIZE])) ^ crc_raw(bytes(r.d[a:a + TR_SIZE]))
            changed += dlt != 0
            out += struct.pack('<I', dlt)
        tabs.append((base, n, alloc_raw(tw, bytes(out))))
    desc = alloc_raw(tw, b''.join(struct.pack('<III', 0x08000000 + b, n, 0x08000000 + t) for b, n, t in tabs))
    # ここでは r3 = CRC（~ の前）、r11 = トレーナーの構造体。r0・r4・r5・r6 はこの後で上書きされるので使ってよい。
    # r1 は飛ぶのに使い、もとの 4 命令でまた作る
    stub = r.add_code('''
        ldr r2, [r2]
        ldrh r1, [r2, #0xa]
        ldrh r2, [r2, #0xc]
        lsls r2, r2, #16
        ldr r6, =0x%X
        movs r5, #%d
    1:
        mov r0, r11
        lsls r0, r0, #7
        lsrs r0, r0, #7
        ldr r4, [r6]
        lsls r4, r4, #7
        lsrs r4, r4, #7
        subs r0, r0, r4
        lsls r4, r0, #30
        bne 2f
        lsrs r0, r0, #2
        ldr r4, =0xC4EC4EC5
        muls r0, r4, r0
        ldr r4, [r6, #4]
        cmp r0, r4
        bhs 2f
        ldr r4, [r6, #8]
        lsls r0, r0, #2
        ldr r0, [r4, r0]
        eors r3, r0
        b 3f
    2:
        adds r6, #12
        subs r5, #1
        bne 1b
    3:
        ldr r0, =0x%X
        bx r0
        .ltorg
    ''' % (0x08000000 + desc, len(tabs), 0x08000000 + SEED_HOOK + 8 + 1))
    # 0xC4EC4EC5 は 13 の逆数（mod 2^32）：(off/4)*inv が 52 の倍数のときだけ番号になる
    r.put(SEED_HOOK, assemble('ldr r1, [pc, #0]\nbx r1\n.word 0x%X' % (0x08000001 + stub), SEED_HOOK), expect)
    return changed


def patch(r, enc, alloc_raw, tw):
    patch_marks(r)
    return {'こうかの しるし': 1, '性格値を英語版と同じにしたトレーナー': patch_trainer_seed(r, alloc_raw, tw)}
