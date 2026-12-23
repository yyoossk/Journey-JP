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


def patch(r, enc, alloc_raw, tw):
    T = load_tr()
    n = 0
    n += startmenu(r, enc, alloc_raw, tw, T)
    return n


if __name__ == '__main__':
    import sys
    if sys.argv[1:2] == ['capture']:
        capture(sys.argv[2])


# ==== DATA（capture で作る。手で書きかえない）
DATA = {
    'startmenu': (
        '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'
        'jmmwqZjOsR3aPRbHkNTQ4PTyuP7gvz7zH/egHzI='
    ),
}
