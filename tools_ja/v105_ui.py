"""v1.0.5 の機能を v1.0.4 の日本語版に足す（v105_ui：画面）

- STARTメニューを v1.0.5 の 剣盾ふう（赤と白・黒い帯）にする。v1.0.5 の絵（BG1・BG2 の絵と地図・パレット）は
  ハーネスで v1.0.5 を動かして画面から取ったもの（work/v105_ui/startmenu.bin。作り方は work/v105_ui/capture.py）。
  v1.0.5 の START メニューのプログラムは v1.0.4 とほぼ同じ作りで、絵とパレットの読みこみ・半透明・BG2 のななめの
  スクロール・左上の「SELECT まとめ」の窓（窓 4）だけがちがう。
- 訳は tr/manual_v105_ui.txt（「@@ 英語」の次の行が日本語）
"""
import os, struct

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
WORK = os.path.join(ROOT, 'work', 'v105_ui')

# v1.0.4 の関数（Thumb の番地 +1 はつけない）
LoadPalette = 0x081CB8A4            # (src, offset（色の番号）, size（バイト）)
GetBgTilemapBuffer = 0x080F36A8
CopyBgTilemapBufferToVram = 0x080F3754
ChangeBgY = 0x080F3410              # (bg, value, op)
InitWindowsChecked = 0x082A6044     # (templates, sizeof(templates))
FillWindowPixelBuffer = 0x082A650C  # (win, fill)
PutWindowTilemap = 0x082A6188       # (win)
CopyWindowToVram = 0x082A60B4       # (win, mode)
AddTextPrinterParameterized4 = 0x081B0400   # (win, font, x, y, letterSpacing, lineSpacing, colors, speed, str)
GetStringCenterAlignXOffset = 0x08185DE0    # (font, str, width)
GetStringWidth = 0x08275224         # (font, str, letterSpacing)

SetMainCallback2 = 0x081A79C4
PlaySE = 0x08237D2C
Memset = 0x08001F7C                 # (dst, value, size)
FlagGet = 0x081391F0
GetOption = 0x081801F0              # ゲーム中の せってい（id 0〜0x22）
CB2_ReturnToFieldWithOpenMenu = 0x081C930D

SM_VBLANK = 0x08293D79              # STARTメニューの VBlank（BG2 を横にスクロール）
SM_VBLANK_LIT = 0x2955CC
SM_BLDCNT_LIT = 0x2955C0            # STARTメニューを開く所の SetGpuReg(BLDCNT, 0x2642)
SM_BLDALPHA_LIT = 0x2955C4          # SetGpuReg(BLDALPHA, 0x040C)
SM_WINTMPL = 0x123E86C              # STARTメニューの窓の表（4 つ＋おわり）
SM_LEVELCAP_COLORS = 0x0923E782     # 「レベルせいげん」の字の色


# ---------------------------------------------------------------- v1.0.5 の画面から取った絵
#   python3 -I tools_ja/v105_ui.py capture セーブ（v1.0.4 か v1.0.5 の .sav。マサラタウンの家の中など、外にいるもの）
#   で取りなおして、このファイルの最後の DATA を書きかえる
def capture(sav):
    import sys, shutil, tempfile, base64, zlib
    sys.path.insert(0, os.path.join(HERE, 'harness'))
    from gba import GBA
    t = tempfile.mkdtemp()
    s = os.path.join(t, 'a.sav')
    shutil.copy(sav, s)
    g = GBA(os.path.join(ROOT, 'roms', 'journey_v105.gba'), sav=s)
    g.run(400)
    for i in range(12):
        g.press('a'); g.run(60)
    g.run(200)
    for i in range(15):
        g.press('b'); g.run(40)
    g.run(100)
    g.press('start'); g.run(100)
    v = g.read(0x6000000, 0x10000)
    p = g.read(0x5000000, 0x400)
    g.close()
    pal = lambda i: p[i * 32:i * 32 + 32]
    sm = (v[0x0000:74 * 32] + v[0xF800:0x10000] + v[0xC000:0xC000 + 101 * 32] + v[0xE800:0xF000] +
          pal(0) + pal(2) + pal(13) + pal(14) + pal(16 + 4) + v[0x8000 + 0xB7 * 32:0x8000 + (0xB7 + 22) * 32])
    data = {'startmenu': base64.b64encode(zlib.compress(sm, 9)).decode()}
    me = open(__file__, encoding='utf-8').read()
    head = me[:me.rindex('\n' + '# ==== DATA') + 1]
    out = head + '# ==== DATA（capture で作る。手で書きかえない）\nDATA = {\n'
    for k, b in data.items():
        out += '    %r: (\n' % k + ''.join('        %r\n' % b[i:i + 100] for i in range(0, len(b), 100)) + '    ),\n'
    out += '}\n'
    open(__file__, 'w', encoding='utf-8').write(out)
    print('DATA を書きかえた', {k: len(b) for k, b in data.items()})


def blob(name):
    import base64, zlib
    return zlib.decompress(base64.b64decode(''.join(DATA[name])))


def load_tr():
    tr = {}
    path = os.path.join(ROOT, 'tr', 'manual_v105_ui.txt')
    en = None
    for line in open(path, encoding='utf-8'):
        line = line.rstrip('\n')
        if line.startswith('#') or not line.strip():
            continue
        if line.startswith('@@ '):
            en = line[3:]
            continue
        if en is not None:
            tr[en] = line
            en = None
    return tr


def lz(b):
    import lz77
    return lz77.compress(b)


def unpack_tiles(raw, w, h):
    """w×h 枚（横に w 枚の行が h 行）の 4bpp の絵 → 点の表"""
    px = [[0] * (w * 8) for _ in range(h * 8)]
    for ty in range(h):
        for tx in range(w):
            t = ty * w + tx
            for y in range(8):
                for x in range(8):
                    c = raw[t * 32 + y * 4 + x // 2]
                    px[ty * 8 + y][tx * 8 + x] = (c >> 4) if x & 1 else c & 15
    return px


def pack_tiles(px, w, h):
    out = bytearray(w * h * 32)
    for ty in range(h):
        for tx in range(w):
            t = ty * w + tx
            for y in range(8):
                for x in range(0, 8, 2):
                    out[t * 32 + y * 4 + x // 2] = px[ty * 8 + y][tx * 8 + x] | (px[ty * 8 + y][tx * 8 + x + 1] << 4)
    return bytes(out)


def retext(r, tw, t, en, jp, enc):
    """v1.0.4 の英語の文 t（en）を指している所を、新しく置いた jp に付けかえる（前の訳がどこにあっても）"""
    from charmap import dec
    assert r.src[t:t + len(enc(en, jp=False)) + 1] == enc(en, jp=False) + b'\xff', (hex(t), en)
    o = tw.alloc(enc(jp))
    n = 0
    for p in tw.refs.get(t, []):
        if struct.unpack_from('<I', r.d, p)[0] in (0x08000000 + t, 0x08000000 + tw.done.get(t, t)):
            struct.pack_into('<I', r.d, p, 0x08000000 + o)
            n += 1
    assert n, (hex(t), en)
    return n


def startmenu(r, enc, alloc_raw, tw, T):
    """STARTメニューの見た目を v1.0.5 にする"""
    b = blob('startmenu')
    n1, n2 = 74 * 32, 101 * 32
    o = 0
    bg1t = b[o:o + n1]; o += n1
    bg1m = bytearray(b[o:o + 0x800]); o += 0x800
    bg2t = b[o:o + n2]; o += n2
    bg2m = b[o:o + 0x800]; o += 0x800
    pals = [b[o + 32 * i:o + 32 * i + 32] for i in range(5)]; o += 160
    selw = b[o:o + 22 * 32]; o += 22 * 32
    assert o == len(b)
    # 左上の「SELECT Summary」：v1.0.5 では窓（BG0）だが、v1.0.4 の STARTメニューで窓をもう 1 つ作ると
    # ヒープが足りなくなる（InitWindows が止まる）。v1.0.5 の窓の絵の英語の所を消して日本語を描き、
    # BG1 の絵（74〜95 番、パレット 13）として地図の (1,1)〜(11,2) に置く
    from sprite_text import text
    px = unpack_tiles(selw, 11, 2)
    for y in range(16):
        for x in range(38, 88):
            if px[y][x] in (1, 0xD):
                px[y][x] = 8                 # 英語の「Summary」を消す（黒）
    codes = list(enc(T['{F8 05} Summary'].split('}', 1)[1].strip()))
    text(px, r.d, codes, 40, 84, 2, 13, 1, 1, 0xD, bg=8)
    for y in range(16):
        for x in range(88):
            if px[y][x] == 0:
                px[y][x] = 9                 # 窓の角のすき間は 下の BG1 の赤（パレット 13 の 9 も同じ赤）
    bg1t = bg1t + pack_tiles(px, 11, 2)
    for ty in range(2):
        for tx in range(11):
            struct.pack_into('<H', bg1m, ((1 + ty) * 32 + 1 + tx) * 2, (74 + ty * 11 + tx) | (13 << 12))
    bg1m = bytes(bg1m)
    A = lambda b: 0x08000000 + alloc_raw(tw, b)
    p_bg1t, p_bg1m, p_bg2t, p_bg2m = A(lz(bg1t)), A(lz(bg1m)), A(lz(bg2t)), A(lz(bg2m))
    p_pal = A(b''.join(pals))
    # 開ききる前（BeginNormalPaletteFade の前、0x2953C8）に絵とパレットを v1.0.5 のものにする
    r.hook(0x2953C8, bytes.fromhex('0023 0221 0120 4942'.replace(' ', '')), '''
        push {r4, r5, r6, r7}
        ldr r0, =0x%X
        ldr r1, =0x06000000
        svc #0x12
        ldr r0, =0x%X
        ldr r1, =0x0600C000
        svc #0x12
        ldr r0, =0x%X
        ldr r1, =0x0600E800
        svc #0x12
        movs r0, #1
        ldr r3, =0x%X
        bl 9f
        movs r1, r0
        ldr r0, =0x%X
        svc #0x11
        movs r0, #1
        ldr r3, =0x%X
        bl 9f
        ldr r4, =0x%X
        ldr r5, =PALOFS
        movs r6, #5
    1:
        movs r0, r4
        ldrh r1, [r5]
        movs r2, #32
        ldr r3, =0x%X
        bl 9f
        adds r4, #32
        adds r5, #2
        subs r6, #1
        bne 1b
        pop {r4, r5, r6, r7}
        ldr r2, =RET
        movs r3, #0
        movs r1, #2
        movs r0, #1
        rsbs r1, r1, #0
        bx r2
    9:
        bx r3
        .align 2
    PALOFS:
        .hword 0x00, 0x20, 0xD0, 0xE0, 0x140, 0
        .ltorg
    ''' % (p_bg1t, p_bg2t, p_bg2m, GetBgTilemapBuffer + 1, p_bg1m, CopyBgTilemapBufferToVram + 1, p_pal,
           LoadPalette + 1))

    # 「タウンマップ」→「そらをとぶ」（v1.0.5 で STARTメニューの項目の名前と説明が変わった）
    for t, en in ((0x4B22E3, 'Region Map'), (0x441B35, 'View the Kanto region map & fly')):
        new = {'Region Map': 'Fly', 'View the Kanto region map & fly': 'Fly across Kanto & view map'}[en]
        retext(r, tw, t, en, T[new], enc)

    # 半透明をやめる（v1.0.5：BLDCNT 0x2600、BLDALPHA 0x060A）
    r.put(SM_BLDCNT_LIT, struct.pack('<I', 0x2600), struct.pack('<I', 0x2642))
    r.put(SM_BLDALPHA_LIT, struct.pack('<I', 0x060A), struct.pack('<I', 0x040C))

    # BG2 を ななめに（v1.0.5 は 横と同じだけ 縦にも 動かす）
    vb = r.add_code('''
        push {lr}
        ldr r3, =0x%X
        bl 9f
        movs r0, #2
        movs r1, #0x40
        movs r2, #1
        ldr r3, =0x%X
        bl 9f
        pop {r0}
        bx r0
    9:
        bx r3
        .ltorg
    ''' % (SM_VBLANK, ChangeBgY + 1))
    r.put(SM_VBLANK_LIT, struct.pack('<I', 0x08000001 + vb), struct.pack('<I', SM_VBLANK))
    return 1


# ---------------------------------------------------------------- Journey Summary（STARTメニューで SELECT）
# v1.0.5 は STARTメニューで SELECT を押すと、新しいゲームの せっていの画面を「見るだけ」で開く（0x2CE9AC）。
# いまの せっていの値を読み（0x1BD6E4）、まとめのページから始まり、A で 1 ページ目（きのう）から見る・B でもどる。
# 見るだけのときは 値を変えられず、B で まとめに もどり、まとめで B を押すと STARTメニューに もどる。
# v1.0.4 の せっていの画面（0x0200A7A8 の入れ物、CB2 0x81973BD、毎フレーム 0x8197715）に
# 「見るだけ」の印（VIEW）を足して同じ動きにする。
RULES = 0x0200A7A8                  # せっていの画面の入れ物（0x6C バイト。+0 状態 0 ページ・1 まとめ・2 おわり、+4 ページ、+0x1E+id 値）
RULES_SETUP_CB2 = 0x081973BD
RULES_CATS_LIT = 0x197AEC           # ページの表（16 バイト×5：+0 名前、+4 項目、+8 項目の数）を指す定数
RULES_DRAW_HEADER = 0x081969F0      # 上の帯（ページの名前と L・R）
RULES_TO_SUMMARY = 0x08196F88       # 次のページへ（最後のページなら まとめへ）
RULES_DRAW_TITLE = 0x08190040       # (win, str, 色)
RULES_FILLRECT = 0x0819636C         # (win, 色, x, y, w, h)
JRN = 0x03000AD8                    # Journey の設定の入れ物へのポインタ（+4 'JRN1'）
VIEW = 0x0203FFF0                   # 見るだけの印（EWRAM の使っていない所。0x0203DC00 より後ろは どこも使っていない）


def summary(r, enc, alloc_raw, tw, T):
    cats = struct.unpack_from('<I', r.d, RULES_CATS_LIT)[0]
    assert struct.unpack_from('<I', r.src, RULES_CATS_LIT)[0] == 0x08944570
    s_title = 0x08000000 + tw.alloc(enc(T['Summary']))
    s_bottom = 0x08000000 + tw.alloc(enc(T['Press {F8 00} to inspect rules.\\nPress {F8 01} to return.']))
    colors = 0x08000000 + alloc_raw(tw, bytes([0, 9, 10, 0]))

    # いまの値を読む（v1.0.5 の 0x1BD6E4 にあたる。v1.0.4 の 0x193F8C が書く所の逆）。r0 = id → r0（わからない id は 0xFF）
    getrule = r.add_code('''
        push {r4, lr}
        ldr r1, =0x%X
        ldr r4, [r1]
        ldr r1, [r4, #4]
        ldr r2, =0x314E524A
        cmp r1, r2
        beq 0f
        b 99f
    0:
        cmp r0, #0x0F
        bne 0f
        b 80f
    0:
        cmp r0, #0x10
        bne 0f
        b 81f
    0:
        cmp r0, #0x21
        bne 0f
        b 82f
    0:
        cmp r0, #0x4C
        bne 0f
        b 83f
    0:
        cmp r0, #0x4D
        bne 0f
        b 84f
    0:
        cmp r0, #0x3B
        bhs 1f
        adds r0, r4, r0
        ldrb r0, [r0, #0xC]
        b 98f
    1:
        cmp r0, #0x3F
        bhs 2f
        subs r0, #0x3B
        adds r0, r4, r0
        ldr r1, =0x170
        ldrb r0, [r0, r1]
        b 98f
    2:
        ldr r1, =0x175
        ldrb r2, [r4, r1]
        cmp r0, #0x3F
        bne 3f
        movs r0, #1
        ands r0, r2
        b 98f
    3:
        cmp r0, #0x40
        bne 4f
        lsrs r0, r2, #1
        movs r1, #1
        ands r0, r1
        b 98f
    4:
        ldr r1, =0x638
        ldrb r2, [r4, r1]
        cmp r0, #0x41
        bne 5f
        movs r0, #1
        ands r0, r2
        b 98f
    5:
        cmp r0, #0x42
        bne 6f
        lsrs r2, r2, #1
        movs r0, #3
        ands r2, r0
        movs r0, #1
        cmp r2, #0
        bne 0f
        b 98f
    0:
        movs r0, #0
        cmp r2, #1
        bne 0f
        b 98f
    0:
        movs r0, #2
        b 98f
    6:
        cmp r0, #0x44
        bne 7f
        lsrs r0, r2, #4
        movs r1, #3
        ands r0, r1
        b 98f
    7:
        cmp r0, #0x45
        bne 8f
        lsrs r0, r2, #6
        movs r1, #1
        ands r0, r1
        b 98f
    8:
        cmp r0, #0x46
        bne 9f
        lsrs r0, r2, #7
        b 98f
    9:
        ldr r1, =0x639
        ldrb r2, [r4, r1]
        cmp r0, #0x47
        bne 10f
        movs r0, #7
        ands r0, r2
        b 98f
    10:
        cmp r0, #0x48
        bne 11f
        lsrs r0, r2, #3
        movs r1, #7
        ands r0, r1
        b 98f
    11:
        cmp r0, #0x49
        bne 12f
        @ フラグ 0x4E9〜0x4EB の形 → 表 0x08943E98 の何番目か
        ldr r0, =0x4E9
        bl 70f
        movs r4, r0
        ldr r0, =0x4EA
        bl 70f
        lsls r0, r0, #1
        orrs r4, r0
        ldr r0, =0x4EB
        bl 70f
        lsls r0, r0, #2
        orrs r4, r0
        ldr r1, =0x08943E98
        movs r0, #0
    13:
        ldrb r2, [r1, r0]
        cmp r2, r4
        bne 0f
        b 98f
    0:
        adds r0, #1
        cmp r0, #5
        bne 13b
        b 99f
    12:
        cmp r0, #0x4A
        beq 0f
        b 99f
    0:
        ldr r0, =0x4EC
        bl 70f
        movs r4, r0
        ldr r0, =0x4ED
        bl 70f
        lsls r0, r0, #1
        orrs r4, r0
        ldr r0, =0x4EE
        bl 70f
        lsls r0, r0, #2
        orrs r0, r4
        subs r0, #1
        bpl 0f
        b 99f
    0:
        b 98f
    80:
        ldr r1, =0x639
        ldrb r0, [r4, r1]
        lsrs r0, r0, #6
        b 98f
    84:
        @ カモモンズ（v105_battle：フラグ 0x4EF）
        ldr r0, =0x4EF
        bl 70f
        b 98f
    83:
        ldr r1, =0x63A
        ldrb r0, [r4, r1]
        lsrs r0, r0, #1
        movs r1, #1
        ands r0, r1
        b 98f
    81:
        ldr r1, =0x63A
        ldrb r0, [r4, r1]
        movs r1, #1
        ands r0, r1
        b 98f
    82:
        movs r0, #0x1B
        ldr r3, =0x%X
        bl 71f
        b 98f
    99:
        movs r0, #0xFF
    98:
        pop {r4}
        pop {r1}
        bx r1
    70:
        ldr r3, =0x%X
    71:
        bx r3
        .ltorg
    ''' % (JRN, GetOption + 1, FlagGet + 1))

    # SELECT で開く（STARTメニューの +0x14 に入れる。v1.0.5 の 0x2CE9AC）
    opener = r.add_code('''
        push {r4, r5, r6, r7, lr}
        ldr r0, =0x%X
        movs r1, #0
        movs r2, #0x6C
        ldr r3, =0x%X
        bl 9f
        ldr r4, =0x%X
        movs r0, #0xFF
        strb r0, [r4, #5]
        ldr r5, =0x%X
        movs r6, #5
    1:
        ldr r7, [r5, #4]
        ldrb r0, [r5, #8]
        lsls r0, r0, #2
        movs r1, r0
        lsls r0, r0, #2
        adds r0, r0, r1
        adds r0, r7, r0
        mov r12, r0
    2:
        cmp r7, r12
        beq 4f
        ldrb r0, [r7, #0x10]
        cmp r0, #0
        beq 3f
        ldr r0, [r7]
        mov r1, r12
        push {r1}
        bl GETRULE
        pop {r1}
        mov r12, r1
        ldrb r1, [r7, #0x10]
        cmp r0, r1
        blo 5f
        ldrb r0, [r7, #0x11]
    5:
        ldr r1, [r7]
        adds r1, r4, r1
        strb r0, [r1, #0x1E]
    3:
        adds r7, #20
        b 2b
    4:
        adds r5, #16
        subs r6, #1
        bne 1b
        ldr r0, =0x%X
        movs r1, #1
        strb r1, [r0]
        ldr r0, =0x%X
        ldr r3, =0x%X
        bl 9f
        pop {r4, r5, r6, r7}
        pop {r0}
        bx r0
    GETRULE:
        ldr r3, =0x%X
    9:
        bx r3
        .ltorg
    ''' % (RULES, Memset + 1, RULES, cats, VIEW, RULES_SETUP_CB2, SetMainCallback2 + 1, 0x08000001 + getrule))

    # STARTメニュー：SELECT（0x82944F4：B・START を見る前）。r3 = newKeys、r4 = メニューの入れ物を指す所、r8 = タスク
    sel = r.add_code('''
        movs r2, #4
        tst r2, r3
        bne 1f
        movs r2, #0xA
        tst r2, r3
        beq 2f
        ldr r2, =0x082946CB
        bx r2
    2:
        ldr r2, =0x082944FD
        bx r2
    1:
        ldr r3, [r4]
        ldrb r2, [r3]
        adds r2, r3, r2
        ldrb r2, [r2, #2]
        adds r2, #1
        strb r2, [r4, #9]
        ldr r2, =0x%X
        str r2, [r3, #0x14]
        movs r2, #0
        strb r2, [r3, #0x18]
        movs r2, #1
        strb r2, [r3, #0x13]
        movs r0, #5
        ldr r3, =0x%X
        bl 9f
        ldr r2, =0x08294749
        bx r2
    9:
        bx r3
        .ltorg
    ''' % (0x08000001 + opener, PlaySE + 1))
    r.put(0x2944F4, struct.pack('<HHI', 0x4A00, 0x4710, 0x08000001 + sel), bytes.fromhex('0932 1a42 00d0 e6e0'.replace(' ', '')))

    # 新しいゲームの せっていを開く所（0x197A98）では 印を消す（見るだけの途中でリセットしたとき）
    r.hook(0x197A98, bytes.fromhex('f0b5 134c 6c22 0021'.replace(' ', '')), '''
        ldr r0, =0x%X
        movs r1, #0
        strb r1, [r0]
        push {r4, r5, r6, r7, lr}
        ldr r4, =0x%X
        movs r2, #0x6C
        movs r1, #0
        ldr r3, =RET
        bx r3
        .ltorg
    ''' % (VIEW, RULES))

    # 開き終わる所（0x8197698、BeginNormalPaletteFade の前）：見るだけなら まとめのページにする
    r.hook(0x197698, bytes.fromhex('0023 0321 0120 1022'.replace(' ', '')), '''
        ldr r0, =0x%X
        ldrb r0, [r0]
        cmp r0, #0
        beq 1f
        ldr r0, =0x%X
        movs r1, #4
        strb r1, [r0, #4]
        ldr r3, =0x%X
        bl 9f
    1:
        ldr r0, =RET
        mov r12, r0
        movs r3, #0
        movs r1, #3
        movs r0, #1
        movs r2, #0x10
        bx r12
    9:
        bx r3
        .ltorg
    ''' % (VIEW, RULES, RULES_TO_SUMMARY + 1))

    # まとめのページの上の帯（0x8196FF0：最後のページから まとめへ）：「まとめ」だけにする（v1.0.5 は 新しいゲームの
    # ときも 見るだけのときも「Summary」で、L・R の しるしは出さない）
    r.hook(0x196FF0, bytes.fromhex('5a46 033b 1360 0023'.replace(' ', '')), '''
        movs r0, #1
        movs r1, #0
        ldr r3, =0x%X
        bl 9f
        movs r0, #1
        ldr r1, =0x%X
        ldr r2, =0x%X
        adds r2, #0x50
        ldr r3, =0x%X
        bl 9f
        mov r2, r11
        ldrb r3, [r2, #0x1c]
        movs r1, #2
        orrs r3, r1
        strb r3, [r2, #0x1c]
        mov r2, r11
        movs r3, #1
        str r3, [r2]
        movs r3, #0
        ldr r0, =RET
        bx r0
    9:
        bx r3
        .ltorg
    ''' % (FillWindowPixelBuffer + 1, s_title, cats, RULES_DRAW_TITLE + 1))

    # まとめのページの下（0x8196A5C）：見るだけなら「A で ルールを みる／B で もどる」（ボタンなし）
    r.hook(0x196A5C, bytes.fromhex('f0b5 de46 4546 5746'.replace(' ', '')), '''
        ldr r3, =0x%X
        ldrb r3, [r3]
        cmp r3, #0
        bne 1f
        push {r4, r5, r6, r7, lr}
        mov lr, r11
        mov r5, r8
        mov r7, r10
        ldr r3, =RET
        bx r3
    1:
        push {r4, lr}
        sub sp, #20
        movs r0, #3
        movs r1, #0
        ldr r3, =0x%X
        bl 9f
        movs r3, #5
        str r3, [sp]
        movs r3, #0x16
        str r3, [sp, #4]
        movs r0, #3
        movs r1, #6
        movs r2, #5
        movs r3, #5
        ldr r4, =0x%X
        bl 8f
        movs r3, #3
        str r3, [sp]
        movs r3, #0x14
        str r3, [sp, #4]
        movs r0, #3
        movs r1, #5
        movs r2, #6
        movs r3, #6
        ldr r4, =0x%X
        bl 8f
        movs r3, #0
        str r3, [sp]
        str r3, [sp, #4]
        ldr r3, =0x%X
        str r3, [sp, #8]
        movs r3, #0
        mvns r3, r3
        str r3, [sp, #12]
        ldr r3, =0x%X
        str r3, [sp, #16]
        movs r0, #3
        movs r1, #1
        movs r2, #15
        movs r3, #1
        ldr r4, =0x%X
        bl 8f
        ldr r2, =0x%X
        ldrb r3, [r2, #0x1c]
        movs r1, #8
        orrs r3, r1
        strb r3, [r2, #0x1c]
        add sp, #20
        pop {r4}
        pop {r0}
        bx r0
    8:
        bx r4
    9:
        bx r3
        .ltorg
    ''' % (VIEW, FillWindowPixelBuffer + 1, RULES_FILLRECT + 1, RULES_FILLRECT + 1, colors, s_bottom,
           AddTextPrinterParameterized4 + 1, RULES))

    # まとめのページの ボタン（0x8197880）。r2 = newKeys を読む所。r4 = 2（B）、r3 = 1（A）、r5 = 入れ物
    r.hook(0x197880, bytes.fromhex('714a d28d 1442 00d0'.replace(' ', '')), '''
        ldr r2, =0x03006A18
        ldrh r2, [r2, #0x2e]
        ldr r0, =0x%X
        ldrb r0, [r0]
        cmp r0, #0
        bne 1f
        @ 新しいゲーム：B・「いいえ」で ページへ もどるときは 上の帯を ページのものに もどす
        tst r4, r2
        bne 5f
        movs r3, #1
        tst r3, r2
        beq 2f
        ldrb r3, [r5, #6]
        cmp r3, #1
        bne 2f
    5:
        push {r2}
        ldr r3, =0x%X
        bl 9f
        pop {r2}
    2:
        movs r3, #1
        tst r4, r2
        beq 2f
        ldr r0, =0x081979D3
        bx r0
    2:
        ldr r0, =0x0819788B
        bx r0
    1:
        tst r4, r2
        bne 3f
        movs r3, #1
        tst r3, r2
        bne 4f
        ldr r0, =0x0819790B
        bx r0
    3:
        @ B：STARTメニューへ（おわりの状態にして暗くする）
        movs r0, #5
        ldr r3, =0x%X
        bl 9f
        movs r4, #2
        movs r6, #0
        ldr r0, =0x081978A7
        bx r0
    4:
        @ A：1 ページ目（きのう）から見る
        movs r3, #0
        strb r3, [r5, #4]
        ldr r3, =0x%X
        bl 9f
        ldr r0, =0x081979D3
        bx r0
    9:
        bx r3
        .ltorg
    ''' % (VIEW, RULES_DRAW_HEADER + 1, PlaySE + 1, RULES_DRAW_HEADER + 1))

    # ページの ボタン（0x8197738）：見るだけなら 左右で値を変えない、B で まとめへ
    r.hook(0x197738, bytes.fromhex('3023 1800 c249 0a8e'.replace(' ', '')), '''
        ldr r1, =0x03006A18
        ldrh r2, [r1, #0x30]
        ldr r0, =0x%X
        ldrb r0, [r0]
        cmp r0, #0
        beq 1f
        ldrh r0, [r1, #0x2e]
        movs r3, #2
        tst r0, r3
        bne 2f
        movs r3, #0x30
        bics r2, r3
    1:
        ldr r0, =RET
        mov r12, r0
        movs r3, #0x30
        movs r0, #0x30
        bx r12
    2:
        movs r3, #4
        strb r3, [r5, #4]
        ldr r3, =0x%X
        bl 9f
        ldr r0, =0x08197817
        bx r0
    9:
        bx r3
        .ltorg
    ''' % (VIEW, RULES_TO_SUMMARY + 1))

    # おわり（0x8197800）：見るだけなら 値を書かず、新しいゲームへ進まず STARTメニューへもどる
    r.hook(0x197800, bytes.fromhex('2800 1e30 fcf7 b2fb'.replace(' ', '')), '''
        ldr r0, =0x%X
        ldrb r1, [r0]
        cmp r1, #0
        bne 1f
        @ さかさしんか（id 0x4C）は 0x0200A4FC へ写されないので とっておく
        movs r0, #0x6A
        ldrb r1, [r5, r0]
        movs r0, #0x80
        orrs r1, r0
        ldr r0, =0x203FFF1
        strb r1, [r0]
        movs r0, r5
        adds r0, #0x1e
        ldr r3, =0x08193F6D
        bl 9f
        ldr r3, =RET
        bx r3
    1:
        movs r1, #0
        strb r1, [r0]
        movs r0, r5
        movs r1, #0
        movs r2, #0x6C
        ldr r3, =0x%X
        bl 9f
        ldr r0, =0x%X
        ldr r3, =0x%X
        bl 9f
        ldr r3, =0x08197817
    9:
        bx r3
        .ltorg
    ''' % (VIEW, Memset + 1, CB2_ReturnToFieldWithOpenMenu, SetMainCallback2 + 1))
    return 1


# ---------------------------------------------------------------- 殿堂入り（黒い背景・成績のランク）
# v1.0.5 の殿堂入り（0x81B14CD）は v1.0.4（0x81841A1）と同じ作りで、ちがうのは
#   ・背景の色（パレット 0 の 2・4 番：0x7716→0x18A5、0x76D4→0x1063）と、前のポケモンを暗くする色（0x7716→0x18A5）
#   ・最後の 2 行：「Pokémon Journey - v1.0.5」「Performance: <ランク>」（0x1B2B40）。日本語版は 版を出さず「ポケモン ジャーニー」だけ。ランクは
#     ゲームの記録 62（トレーナー戦の勝ち）・63（負け・引き分け・降参）から：負け 0 で Perfect!、
#     勝ち×100 ≧ 合計×90 で Excellent、75 で Good、50 で Average、それより下は Bad。ランクの字の色は
#     パレット 15 の 3 番に入れる（Perfect 0x135F・Excellent 0x7F6A・Good 0x33AA・Average 0x1A9F・Bad 0x253F）
#   ・記録 62・63 は v1.0.5 で足したもの（ReturnFromBattleToOverworld 0x80ADBD8 の中。v1.0.4 は 0x808D380）
HOF_PAL = 0x8BF594
HOF_PAL_LIT = 0x183094
HOF_DIM_LITS = (0x182C34, 0x18336C, 0x183E60, 0x18402C)
AddTextPrinterParameterized3 = 0x081B0220   # (win, font, x, y, [sp]colors, [sp+4]speed, [sp+8]str)
IncrementGameStat = 0x081C7004


def halloffame(r, enc, alloc_raw, tw, T):
    pal = bytearray(r.src[HOF_PAL:HOF_PAL + 32])
    assert struct.unpack_from('<HH', pal, 4) == (0x7716, 0x109F) and struct.unpack_from('<H', pal, 8)[0] == 0x76D4
    struct.pack_into('<H', pal, 4, 0x18A5)
    struct.pack_into('<H', pal, 8, 0x1063)
    r.put(HOF_PAL_LIT, struct.pack('<I', 0x08000000 + alloc_raw(tw, bytes(pal))), struct.pack('<I', 0x08000000 + HOF_PAL))
    for a in HOF_DIM_LITS:
        r.put(a, struct.pack('<I', 0x18A5), struct.pack('<I', 0x7716))

    # 記録 62・63 を数える（ReturnFromBattleToOverworld の 0x808D394。r4 = gBattleTypeFlags を指す所）
    r.hook(0x8D394, bytes.fromhex('2e4d 2368 2a79 0220'.replace(' ', '')), '''
        ldr r0, [r4]
        ldr r1, =0x01000002
        tst r0, r1
        bne 9f
        movs r1, #8
        tst r0, r1
        beq 9f
        ldr r1, =0x02002A28
        ldrb r1, [r1]
        movs r0, #62
        cmp r1, #1
        beq 8f
        movs r0, #63
        cmp r1, #2
        beq 8f
        cmp r1, #3
        beq 8f
        cmp r1, #9
        bne 9f
    8:
        ldr r3, =0x%X
        bl 7f
    9:
        ldr r5, =0x02002A24
        ldr r3, [r4]
        ldrb r2, [r5, #4]
        movs r0, #2
        ldr r1, =RET
        bx r1
    7:
        bx r3
        .ltorg
    ''' % (IncrementGameStat + 1))

    s1 = 0x08000000 + tw.alloc(enc(T['Pokémon Journey']))
    s2 = 0x08000000 + tw.alloc(enc(T['Performance: ']))
    ranks = [(T[en], col) for en, col in (('Perfect!', 0x135F), ('Excellent', 0x7F6A), ('Good', 0x33AA),
                                           ('Average', 0x1A9F), ('Bad', 0x253F))]
    rtab = alloc_raw(tw, b''.join(struct.pack('<II', 0x08000000 + tw.alloc(enc(j)), c) for j, c in ranks))
    cols = 0x08000000 + alloc_raw(tw, bytes([0, 1, 2, 0, 0, 3, 2, 0]))
    # 最後の 2 行（0x8183A70：窓 0 に「Welcome to Hall of Fame!」（0x8BF5CC）「Pokémon Journey - v1.0.4」（0x8BF5E8）を書く所。
    # ここで 2 行とも 書きかえるので、この 2 つの文は 読まれなくなる）
    r.hook(0x183A70, bytes.fromhex('3900 0022 0831 0120'.replace(' ', '')), '''
        push {r4, r5, r6, r7}
        sub sp, #16
        @ ランク：r7 = 表の行
        ldr r0, =0x030054DC
        ldr r0, [r0]
        ldr r1, =0x030054D8
        ldr r1, [r1]
        adds r1, #0xAC
        ldr r1, [r1]
        ldr r2, =0x1688
        ldr r4, [r0, r2]
        eors r4, r1
        adds r2, #4
        ldr r5, [r0, r2]
        eors r5, r1
        ldr r7, =0x%X
        cmp r5, #0
        beq 1f
        adds r5, r4, r5
        movs r0, #100
        muls r4, r0
        movs r6, #4
        ldr r3, =RATES
    2:
        adds r7, #8
        subs r6, #1
        beq 1f
        ldrb r0, [r3]
        adds r3, #1
        muls r0, r5
        cmp r4, r0
        blo 2b
    1:
        @ パレット 15 の 3 番 = ランクの色
        movs r0, r7
        adds r0, #4
        movs r1, #0xF3
        movs r2, #2
        ldr r3, =0x%X
        bl 9f
        movs r0, #0
        movs r1, #0
        ldr r3, =0x%X
        bl 9f
        movs r0, #0
        ldr r3, =0x%X
        bl 9f
        @ 1 行目
        movs r0, #1
        ldr r1, =0x%X
        movs r2, #0
        ldr r3, =0x%X
        bl 9f
        movs r2, #0xD0
        subs r2, r2, r0
        asrs r2, r2, #1
        bpl 3f
        movs r2, #0
    3:
        ldr r3, =0x%X
        str r3, [sp]
        movs r3, #0
        str r3, [sp, #4]
        ldr r3, =0x%X
        str r3, [sp, #8]
        movs r0, #0
        movs r1, #1
        movs r3, #1
        ldr r4, =0x%X
        bl 8f
        @ 2 行目：「せいせき: 」＋ランク（色つき）
        movs r0, #1
        ldr r1, =0x%X
        movs r2, #0
        ldr r3, =0x%X
        bl 9f
        movs r6, r0
        movs r0, #1
        ldr r1, [r7]
        movs r2, #0
        ldr r3, =0x%X
        bl 9f
        adds r0, r0, r6
        movs r5, #0xD0
        subs r5, r5, r0
        asrs r5, r5, #1
        bpl 3f
        movs r5, #0
    3:
        ldr r3, =0x%X
        str r3, [sp]
        movs r3, #0
        str r3, [sp, #4]
        ldr r3, =0x%X
        str r3, [sp, #8]
        movs r0, #0
        movs r1, #1
        movs r2, r5
        movs r3, #0x11
        ldr r4, =0x%X
        bl 8f
        ldr r3, =0x%X
        str r3, [sp]
        movs r3, #0
        str r3, [sp, #4]
        ldr r3, [r7]
        str r3, [sp, #8]
        movs r0, #0
        movs r1, #1
        adds r2, r5, r6
        movs r3, #0x11
        ldr r4, =0x%X
        bl 8f
        movs r0, #0
        movs r1, #3
        ldr r3, =0x%X
        bl 9f
        add sp, #16
        pop {r4, r5, r6, r7}
        ldr r0, =0x08183AFF
        bx r0
    8:
        bx r4
    9:
        bx r3
    RATES:
        .byte 90, 75, 50, 0
        .ltorg
    ''' % (0x08000000 + rtab, LoadPalette + 1, FillWindowPixelBuffer + 1, PutWindowTilemap + 1,
           s1, GetStringWidth + 1, cols, s1, AddTextPrinterParameterized3 + 1,
           s2, GetStringWidth + 1, GetStringWidth + 1, cols, s2, AddTextPrinterParameterized3 + 1,
           cols + 4, AddTextPrinterParameterized3 + 1, CopyWindowToVram + 1))
    return 1


# ---------------------------------------------------------------- さかさしんか（Reverse evo）
# v1.0.5 は 新しいゲームの「チャレンジ」に「Reverse evo」（オフ／オン）を足した。オンのとき、ひんしになる
# じぶんの ポケモンは 進化前の すがたに もどる（「{FD 13} devolved into\n{FD 00}!」）。
# v1.0.4 の入れ物は 値が 0x1E+id で 0x6C バイトまでなので、id は あいている 0x4C を使う（v1.0.5 は 0x4E）。
# 決めた値は JRN+0x63A の bit1 に入れる（bit0 は v105_code の しんかのきせき）。
REVEVO_ID = 0x4C
REVEVO_STASH = 0x0203FFF1           # 新しいゲームの せっていを決めたとき〜 JRN に書くまで（0x80|値）
GetMonData = 0x081EC9AC
SetMonData = 0x081E89D0
CalculateMonStats = 0x081EDDF0
BattleScriptPush = 0x080D0B34
BS_HandleFormChange = 0x080B899D    # callnative の先（Thumb）
gBattlescriptCurrInstr = 0x02002948
gBattleMons = 0x02002D4C            # 0x8C バイトおき：+0 種族、+2〜+0xA 能力、+0x14 個体値と特性の番号（bit30-31）、
                                    # +0x20 特性、+0x22〜0x24 タイプ、+0x2A HP、+0x2E 最大HP、+0x4C 性格値
gBattleScriptingBattler = 0x02002973
gBattleStructPerBattler = 0x02002950   # 1 つ 12 バイトの ポインタ（Cmd_tryfaintmon の +0xA と同じ。+8 は こうたいしたときの HP）
STRID_EMPTY = 276                      # 中身のない文（v1.0.5 も 276 = 0x114）
BS_SwitchInAbilities = 0x080B8095      # callnative：出たときの とくせい（v1.0.5 の 0x80D8ED5 と同じ）
gBattleTypeFlags = 0x02002924
gPlayerParty = 0x02036130
gBattlerPartyIndexes = 0x02002940
GetBattlerSide = 0x0806AE9C
GetActiveGimmick = 0x08080378       # gBattleStruct + 0x30B + 6×がわ + 番号（4 = ダイマックス。v1.0.5 も 0x30B）
UndoDynamax = 0x0807445C            # v1.0.5 の 0x8086628
TryUpdateEvolutionTracker = 0x080E3CEC   # v1.0.5 の 0x8102A94
SPECIES_INFO = 0x089C5278           # gSpeciesInfo（0x108 バイトおき。+6・+7 タイプ、+0x18 特性 3 つ、+0xA0 進化の表）
NUM_SPECIES = 0x625
STR_TABLE_LITS = (0x94EFC, 0x961B0, 0x14EFD8, 0x14F3EC, 0x14F4E8, 0x14FC5C, 0x1502EC, 0x1506E4)
STR_TABLE = 0x0853141C              # gBattleStringsTable - 8 番（文の番号 n は *(STR_TABLE + 4n)。8〜720）


def reverse_evo(r, enc, alloc_raw, tw, T):
    # 呼ぶ 関数の はじめが v1.0.4 の とおりか
    for f, b in ((GetBattlerSide, '0221 284a'), (GetActiveGimmick, '30b5 0406 0a4b'), (UndoDynamax, 'f0b5 0406 240e'),
                 (TryUpdateEvolutionTracker, 'f0b5 4d46')):
        b = bytes.fromhex(b.replace(' ', ''))
        assert bytes(r.src[f - 0x08000000:f - 0x08000000 + len(b)]) == b, hex(f)
    # --- たたかいの文の表を 1 つのばす（721 番）
    cur = struct.unpack_from('<I', r.d, STR_TABLE_LITS[0])[0]
    for a in STR_TABLE_LITS:
        assert struct.unpack_from('<I', r.src, a)[0] == STR_TABLE
        assert struct.unpack_from('<I', r.d, a)[0] == cur
    o = cur - 0x08000000
    n = 8
    while 0x08000000 <= struct.unpack_from('<I', r.d, o + 4 * n)[0] < 0x0A000000:
        n += 1
    sid = n
    msg = 0x08000000 + tw.alloc(enc(T['{FD 13} devolved into\\n{FD 00}!']))
    tab = alloc_raw(tw, bytes(r.d[o:o + 4 * n]) + struct.pack('<I', msg))
    for a in STR_TABLE_LITS:
        r.put(a, struct.pack('<I', 0x08000000 + tab))
    # BufferStringBattle（0x809605A）の「番号 ≦ 0x2D0」を ≦ 0x2D4 に（movs r3,#0xB4 → #0xB5。lsls r3,#2 はそのまま）
    assert sid <= 0x2D4
    r.put(0x9605A, b'\xb5\x23', b'\xb4\x23')

    # --- 「チャレンジ」の ページに「さかさしんか」を足す（「ぼうけんを はじめる」の前）
    cats = struct.unpack_from('<I', r.d, RULES_CATS_LIT)[0] - 0x08000000
    c4 = cats + 16 * 4
    opts, cnt = struct.unpack_from('<IB', r.d, c4 + 4)
    items = [bytes(r.d[opts - 0x08000000 + 20 * i:opts - 0x08000000 + 20 * i + 20]) for i in range(cnt)]
    assert struct.unpack_from('<I', items[-1])[0] == 0x4B and all(struct.unpack_from('<I', it)[0] != REVEVO_ID for it in items)
    inv = [it for it in items if struct.unpack_from('<I', it)[0] == 0x3E][0]      # さかさバトル（オフ／オン）
    descs = alloc_raw(tw, struct.pack('<II', *[0x08000000 + tw.alloc(enc(T[e])) for e in (
        'Pokémon faint normally at 0 HP.', 'Fainted Pokémon regress to a\\npre-evolution instead of fainting.')]))
    new = struct.pack('<IIII', REVEVO_ID, 0x08000000 + tw.alloc(enc(T['Reverse evo'])),
                      struct.unpack_from('<I', inv, 8)[0], 0x08000000 + descs) + bytes([2, 0, 0, 0])
    lst = alloc_raw(tw, b''.join(items[:-1]) + new + items[-1])
    r.put(c4 + 4, struct.pack('<I', 0x08000000 + lst))
    r.d[c4 + 8] = cnt + 1

    # --- 決めた値を JRN に書く：0x8193F8C（新しいゲームの はじめに せっていを書く所）の おわり 0x8193FC0
    r.hook(0x193FC0, bytes.fromhex('80bc b846 f0bc 01bc'.replace(' ', '')), '''
        ldr r0, =0x%X
        ldrb r1, [r0]
        lsrs r2, r1, #7
        beq 1f
        movs r2, #0
        strb r2, [r0]
        ldr r0, =0x%X
        ldr r0, [r0]
        ldr r2, =0x63A
        ldrb r3, [r0, r2]
        movs r2, #2
        bics r3, r2
        lsls r1, r1, #31
        lsrs r1, r1, #30
        orrs r3, r1
        ldr r2, =0x63A
        strb r3, [r0, r2]
    1:
        pop {r7}
        mov r8, r7
        pop {r4, r5, r6, r7}
        pop {r0}
        bx r0
        .ltorg
    ''' % (REVEVO_STASH, JRN))

    # --- 進化前をさがす（r0 = 種族 → r0 = 進化前、なければ 0）
    preevo = r.add_code('''
        push {r4, r5, r6, lr}
        movs r4, r0
        movs r5, #1
        ldr r6, =0x%X
    1:
        movs r0, #0x84
        lsls r0, r0, #1
        muls r0, r5
        adds r0, r0, r6
        adds r0, #0xA0
        ldr r1, [r0]
        cmp r1, #0
        beq 3f
    2:
        ldrh r2, [r1]
        ldr r3, =0xFFFF
        cmp r2, r3
        beq 3f
        ldrh r2, [r1, #4]
        cmp r2, r4
        beq 4f
        adds r1, #12
        b 2b
    3:
        adds r5, #1
        ldr r0, =0x%X
        cmp r5, r0
        blo 1b
        movs r5, #0
    4:
        movs r0, r5
        pop {r4, r5, r6}
        pop {r1}
        bx r1
        .ltorg
    ''' % (SPECIES_INFO, NUM_SPECIES))

    # たたかいの スクリプト：すがたを かえる（v1.0.4 の BattleScript_BattlerFormChangeNoPopup と同じ流れ）→ 文
    # v1.0.5（0x8349E25）と同じ：まず 文の窓を からに（276 番は 中身のない文）、おわりに 出たときの とくせい（いかく など、
    # 0x80B8094 は v1.0.5 の 0x80D8ED4 と同じ callnative）
    script = alloc_raw(tw, bytes([0x0C]) + struct.pack('<H', STRID_EMPTY) + bytes([0x0E]) + struct.pack('<H', 1) +
                       bytes([0xFA]) + struct.pack('<I', BS_HandleFormChange) + bytes([10, 0, 1]) +
                       bytes([0x3B, 10, 24]) + struct.pack('<I', 0) + bytes([0x06]) +
                       bytes([0xFA]) + struct.pack('<I', BS_HandleFormChange) + bytes([10, 1, 1]) +
                       bytes([0x0C]) + struct.pack('<H', sid) + bytes([0x0E]) + struct.pack('<H', 0x40) +
                       bytes([0xFA]) + struct.pack('<I', BS_SwitchInAbilities) + bytes([10]) +
                       bytes([0x33]))

    # --- ひんしの かわりに 進化前に もどす（r0 = たたかう ポケモン → r0 = もどしたら 1。もどしたら
    #     てもちと gBattleMons の 種族・能力・HP（いっぱい）・タイプ・特性をかえ、gBattleScripting.battler を入れる）
    #     v1.0.5 の 0x80FCE28 と同じく：トレーナー戦だけ（野生では もどらない）、じぶん・あいて どちらの ポケモンも、
    #     じょうたいいじょう・のうりょくの ランク・ほかの たたかいの じょうたい（+0x54〜0x83）を もとにもどし、
    #     3 つめの タイプを なしに、こうたいしたときの HP（*0x2002950 + 12×番号 + 8）を いっぱいにする。
    #     ニックネームは v1.0.5 も かえない（HP の窓・文の名前は もとの すがたの まま。英語版で ためして 同じ）
    devolve = r.add_code('''
        push {r4, r5, r6, r7, lr}
        sub sp, #8
        movs r4, r0
        @ せってい（JRN+0x63A の bit1）
        ldr r0, =0x%X
        ldr r0, [r0]
        ldr r1, [r0, #4]
        ldr r2, =0x314E524A
        cmp r1, r2
        bne 80f
        ldr r2, =0x63A
        ldrb r1, [r0, r2]
        lsrs r1, r1, #2
        bcc 80f
        @ 通信でない・トレーナー戦（BATTLE_TYPE_TRAINER）
        ldr r0, =0x%X
        ldr r0, [r0]
        movs r1, #2
        tst r0, r1
        bne 80f
        movs r1, #8
        tst r0, r1
        beq 80f
        @ たおれた ばかりの しるし（gBattleStruct + 12×番号 + 0xA の bit1）なら もどさない（v1.0.5 と同じ）
        ldr r0, =0x%X
        ldr r0, [r0]
        lsls r1, r4, #1
        adds r1, r1, r4
        lsls r1, r1, #2
        adds r0, r0, r1
        ldrb r0, [r0, #0xA]
        lsls r0, r0, #30
        bmi 80f
        @ r6 = gBattleMons[r4]
        movs r6, #0x8C
        muls r6, r4
        ldr r0, =0x%X
        adds r6, r6, r0
        ldrh r0, [r6]
        bl PRE
        str r0, [sp]
        cmp r0, #0
        bne 10f
        @ メガシンカ・ゲンシカイキ・ウルトラバースト（種族の +0x8C の bit6・bit7、+0x8D の bit0）は
        @ もとの すがた（gBattleStruct の changedSpecies）の 進化前に もどる（v1.0.5 と同じ）
        ldrh r0, [r6]
        movs r1, #0x84
        lsls r1, r1, #1
        muls r0, r1
        ldr r1, =0x%X
        adds r0, r0, r1
        adds r0, #0x8C
        ldrb r1, [r0]
        lsrs r1, r1, #6
        bne 11f
        ldrb r1, [r0, #1]
        lsls r1, r1, #31
        beq 80f
    11:
        bl CS
        ldrh r0, [r0]
        lsls r0, r0, #21
        lsrs r0, r0, #21
        beq 80f
        ldrh r1, [r6]
        cmp r0, r1
        beq 80f
        bl PRE
        str r0, [sp]
        cmp r0, #0
        beq 80f
    10:
        @ ダイマックス中なら もとにもどす（GetActiveGimmick = 4 → UndoDynamax）
        movs r0, r4
        ldr r3, =0x%X
        bl 99f
        cmp r0, #4
        bne 12f
        movs r0, r4
        ldr r3, =0x%X
        bl 99f
    12:
        @ changedSpecies が なければ 今の 種族を 入れる（たたかいの あと もとの すがたに もどる。v1.0.5 と同じ）
        bl CS
        ldrh r1, [r0]
        lsls r2, r1, #21
        bne 13f
        ldrh r2, [r6]
        lsls r2, r2, #21
        lsrs r2, r2, #21
        orrs r1, r2
        strh r1, [r0]
    13:
        @ てもちの ポケモン（gPlayerParty + 600×がわ + 100×gBattlerPartyIndexes。あいては gEnemyParty）
        movs r0, r4
        ldr r3, =0x%X
        bl 99f
        movs r1, #0x96
        lsls r1, r1, #2
        muls r0, r1
        ldr r1, =0x%X
        lsls r2, r4, #1
        ldrh r1, [r1, r2]
        movs r2, #100
        muls r1, r2
        adds r0, r0, r1
        ldr r7, =0x%X
        adds r7, r7, r0
        b 3f
    80:
        b 90f
    3:
        movs r0, r7
        movs r1, #18
        mov r2, sp
        ldr r3, =0x%X
        bl 99f
        movs r0, r7
        ldr r3, =0x%X
        bl 99f
        movs r0, r7
        movs r1, #65
        ldr r3, =0x%X
        bl 99f
        str r0, [sp, #4]
        movs r0, r7
        movs r1, #10
        add r2, sp, #4
        ldr r3, =0x%X
        bl 99f
        ldr r0, [sp]
        strh r0, [r6]
        @ 能力 66〜70（こうげき・ぼうぎょ・すばやさ・とくこう・とくぼう）は gBattleMons の +2〜+0xA と同じ順
        movs r5, #0
    4:
        movs r0, r7
        movs r1, #66
        adds r1, r1, r5
        ldr r3, =0x%X
        bl 99f
        lsls r1, r5, #1
        adds r1, r6, r1
        strh r0, [r1, #2]
        adds r5, #1
        cmp r5, #5
        bne 4b
        ldr r0, [sp, #4]
        strh r0, [r6, #0x2A]
        strh r0, [r6, #0x2E]
        ldr r0, [sp]
        movs r1, #0x84
        lsls r1, r1, #1
        muls r0, r1
        ldr r1, =0x%X
        adds r0, r0, r1
        movs r2, r6
        adds r2, #0x22
        ldrb r1, [r0, #6]
        strb r1, [r2]
        ldrb r1, [r0, #7]
        strb r1, [r2, #1]
        ldr r1, [r6, #0x14]
        lsrs r1, r1, #30
        lsls r1, r1, #1
        adds r1, r0, r1
        ldrh r1, [r1, #0x18]
        cmp r1, #0
        bne 5f
        ldrh r1, [r0, #0x18]
    5:
        strh r1, [r6, #0x20]
        movs r2, r6
        adds r2, #0x24
        movs r1, #0x0A
        strb r1, [r2]
        @ じょうたいいじょう（てもち +0x50・gBattleMons +0x50）、+0x54〜0x83 を 0 に、ランクを 6 に
        movs r0, #0
        str r0, [r7, #0x50]
        str r0, [r6, #0x50]
        movs r1, #0x54
    7:
        str r0, [r6, r1]
        adds r1, #4
        cmp r1, #0x84
        blo 7b
        ldr r0, =0x06060606
        str r0, [r6, #0x18]
        str r0, [r6, #0x1C]
        @ こうたいしたときの HP
        ldr r0, =0x%X
        ldr r0, [r0]
        lsls r1, r4, #1
        adds r1, r1, r4
        lsls r1, r1, #2
        adds r0, r0, r1
        ldr r1, [sp, #4]
        strh r1, [r0, #8]
        @ カモモンズ（v1.0.5 と同じく タイプを書いたあと よぶ。0x8240BBC：r0 = gBattleMons の 1 つ）
        movs r0, r6
        ldr r3, =0x08240BBD
        bl 99f
        @ gBattleStruct->moveDamage[番号]（+0x434）を 0 に（v1.0.5 と同じ）
        ldr r0, =0x%X
        ldr r0, [r0]
        lsls r1, r4, #1
        adds r0, r0, r1
        ldr r1, =0x434
        movs r2, #0
        strh r2, [r0, r1]
        ldr r0, =0x%X
        strb r4, [r0]
        movs r0, #1
        b 91f
    90:
        movs r0, #0
    91:
        add sp, #8
        pop {r4, r5, r6, r7}
        pop {r1}
        bx r1
    @ r0 = &gBattleStruct->partyState[がわ][gBattlerPartyIndexes[r4]] の changedSpecies（+0x30 + 8×(6×がわ + 番号) + 2）
    CS:
        push {lr}
        movs r0, r4
        ldr r3, =0x%X
        bl 99f
        movs r1, #6
        muls r0, r1
        ldr r1, =0x%X
        lsls r2, r4, #1
        ldrh r1, [r1, r2]
        adds r0, r0, r1
        lsls r0, r0, #3
        ldr r1, =0x%X
        ldr r1, [r1]
        adds r0, r0, r1
        adds r0, #0x32
        pop {r1}
        bx r1
    PRE:
        ldr r3, =0x%X
    99:
        bx r3
        .ltorg
    ''' % (JRN, gBattleTypeFlags, gBattleStructPerBattler, gBattleMons, SPECIES_INFO,
           GetActiveGimmick + 1, UndoDynamax + 1, GetBattlerSide + 1, gBattlerPartyIndexes, gPlayerParty,
           SetMonData + 1, CalculateMonStats + 1, GetMonData + 1, SetMonData + 1, GetMonData + 1,
           SPECIES_INFO, gBattleStructPerBattler, gBattleStructPerBattler, gBattleScriptingBattler,
           GetBattlerSide + 1, gBattlerPartyIndexes, gBattleStructPerBattler, 0x08000001 + preevo))

    # Cmd_tryfaintmon（0x80AE9D8）の ひんしにする所（0x80AEA5C：r4 = たたかう ポケモン、r5 = スクリプトの今の所）
    r.hook(0xAEA5C, bytes.fromhex('2000 3af0 6ff9 e81d'.replace(' ', '')), '''
        movs r0, r4
        ldr r3, =0x%X
        bl 9f
        cmp r0, #0
        beq 1f
        adds r0, r5, #7
        ldr r3, =0x%X
        bl 9f
        ldr r3, =0x%X
        ldr r0, =0x%X
        str r0, [r3]
        ldr r0, =0x080AE9FF
        bx r0
    1:
        movs r0, r4
        ldr r3, =0x080E8D41
        bl 9f
        adds r0, r5, #7
        ldr r3, =RET
    9:
        bx r3
        .ltorg
    ''' % (0x08000001 + devolve, BattleScriptPush + 1, gBattlescriptCurrInstr, 0x08000000 + script))

    # わざのあとの ひんし（MoveEnd の FAINT_BLOCK_FAINT_TARGET。この case の はじめ 0x809E0F8：r4 = cv）
    # v1.0.5（0x80B779A）と同じく、さきに もどすかを みて、もどしたら TryUpdateEvolutionTracker（0x1F：たおした数。
    # ドドゲザン など）を よばない。もどさなければ もとの とおり 0x1F を よび、0x809E102 から つづける
    r.hook(0x9E0F8, bytes.fromhex('0022 0121 1f20 45f0'.replace(' ', '')), '''
        ldrb r0, [r4]
        lsls r0, r0, #0x1a
        lsrs r0, r0, #0x1d
        ldr r3, =0x%X
        bl 9f
        cmp r0, #0
        beq 1f
        ldr r0, =0x%X
        ldr r3, =0x080D0BB5
        bl 9f
        ldr r3, =0x0809E113
        bx r3
    1:
        movs r2, #0
        movs r1, #1
        movs r0, #0x1f
        ldr r3, =0x%X
        bl 9f
        ldr r3, =0x0809E103
    9:
        bx r3
        .ltorg
    ''' % (0x08000001 + devolve, 0x08000000 + script, TryUpdateEvolutionTracker + 1))
    return sid


def patch(r, enc, alloc_raw, tw):
    T = load_tr()
    n = 0
    n += startmenu(r, enc, alloc_raw, tw, T)
    n += summary(r, enc, alloc_raw, tw, T)
    n += halloffame(r, enc, alloc_raw, tw, T)
    reverse_evo(r, enc, alloc_raw, tw, T)
    n += 1
    return n


if __name__ == '__main__':
    import sys
    if sys.argv[1:2] == ['capture']:
        capture(sys.argv[2])


# ==== DATA（capture で作る。手で書きかえない）
DATA = {
    'startmenu': (
        'eNrtWs1v3EQUN9/JQujasGUTsnRsDDgwfIaStFBItkmaz3aTNGmbNF9t7xxyWKQipenJjbRSLxwiuOS4K3FHQuLYuy8oBxbNf8CF'
        'e3ljj9dje2a8yQmp/k1+Wa+ffzNv3nszdhRrmhqHWWi1WpRNjicCjEFZ4MihqPJNB0TfejXt8SF1uPcxuBXamZdNjq2IHW8LHLWI'
        '1JuiTnuCD512WOTYDegYAVsRmxHpGAG1iIWIfF8lbuwanTucOHzkujG6cWYhTGNdQt/PVsRUngtB/oR5pDGr0RyVgLUSnKkl88dj'
        'BZC0w5RcnknUFb7X45XaFNUBhwGgDh8cs/MMfTziqCfJ+yrRt6IaSdcJ9SFiCVhkrOkQ+5JozBjDWmuJ8wh91JI55PMY1l2tRHMZ'
        'z08yh8n8UQhy0uTY7X7hwo/bOgBCHA8Yo5gOD6tyNDycYVfY6vpRq75fPqrvu+V6/z7UW/9+/bAJbAEH9sG3A8ojYPkIPDwCDzn6'
        'GqqlfdC+4GKeVHPE+mCMT1yAcP6tYP3Kcu9DOq8QCX+SVMDfLwsPXLegUWquaI9O+i64v6T2ZJ6iPZmnlr5f6MGezVhUr2HZvhyu'
        'E9m+HK4T/94QY4kbv6Yn98ym4P5XkN//KFL7pmj9ydZoxh5bVNnZ/iS9d3L5KcjylNrThPc/TXr/U957uOcH6TOE4v6TjM9P9LkB'
        'nh/85wj6PAH4PQPPEVV7nrxAXiQvCdrLQNq/Sv0KqHtILylIWpb+VdC/Rvoy9K+TM4JWBL0OeoO8Qd6UtEBfEurPkrdAXSb90tGD'
        '8QfI28J2lgyCvqJQB/p3JLaz5BzoETGJJW0q/bvEJu8JZxa1QP8++SDVHDJEPsxQn1GO/xHB5OMu9J+QT4XtM/I5+YIMK5u8fr6E'
        '2J0nGvmKjGTEX6wfBf0F0F/MzJ9Y/zXovwH9JfIt+Y6MSZpMPw7qKqiDdvL1cxn0Ex1934n1k6Cf6uivCGtvmtXfDDl9+z/oc+TI'
        'kSNHjhw5cuR4ltDFvwCsgKaAFoUB1OM0OuRgxvuxfJpWB0wDZ43OoD678dHQLRH09Pd4n8nvaZihG6ZwYA50LnA5m1vQrcCH+PUA'
        'w79OPINUIlJ2NaNciK/w/Q0pSKDB/FOER5kmPhGiGKrmG68/X2sm+2D1Z6jiG/WTvlAX1kw0IVHNJCeQzHncnM4ri5k0ohwtiT1a'
        'QyxvppUJg5+LwdW/oU5vEMeQJl89ZhSvDsPS8S83Yr7q8VozJeue92cMjaFxVEVjfruMJtAkmrQn7Cl0BU3Dmao9bge2GTSL5tA8'
        'WkAL9rw9Z8/aM8xyFV1j+hpa9D8X7RqzXbOvsiPaltAyug5t2V7izoLeYXpn0T9axDXM9Dimd5ad69CW8RKOzo47VVBN4yt4Ck84'
        'k84knsCXmb2Kx9nRjDPrzDnzzoKzgOfxHJ7FM8yyglbRDXQT3YLjNbSO1u01NuZttGqv+McbaBNtoe3OmNv2lr1pb9hBHzvoDhoT'
        'tLtoxw7G3kT3UtZ70MMODmK76dxzUna8iYMY7zh3saj/O3gVr/iWDWfT2XK2O31s4y1Qb/i2FWfVuc30a866s47X4NstfBPfwN3k'
        'V1UfXeZXXh9d5FdVH93kV1UfWfnNqo+s/GbVR1Z+s+ojK7/d1Ee+/vP1n6//Z3P9j+7Onv/n0p9LT/dWrIGRP+Zm7yzv/bzbN/Lv'
        '+i3z3MWlKU0b3X26J//75tyPT/eqPRe+p/z10i78f/2vwd/KmlbtGRp6Mjg0RO1/3//l/mntD9xTAd6rKZsBBUb6DGTBY55h6jK7'
        'ZRoWmMX6h65rmG4ZrGWhveG6bc91G22vrHKyUml4Krvn6mq7Xmmo9RQ99B0LyrqEQtC4a/D6B4sji6dD42V13q0C0DgaECj4NMK/'
        'N3g7mE0aR4v+Ftghhsc0yjSWuuUeWw+5d7eoveGV2x7E0fN0vV2ptBvHx7y9Aud5thvtdsxeaXs0zpVKxYND77jRiNmhz4bXKEMi'
        'jmmwqZjOsR3aPRbHkNTQ4PTyuP7gvz7zH/egHzI='
    ),
}
