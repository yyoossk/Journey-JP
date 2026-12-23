"""たたかいの とくせいの帯（0x80F82F0 の関数）の 字を、英語の字体 14 のような ふちどりの字にする。

  英語の字体 14 は ふち（色 2）の ついた字で、背景（色 0）は すけて 帯の絵が 見える。
  日本語では 字体 14 を FONT_SMALL の 日本語の字で 描くので ふちが なく、帯の線（スプライトの 18・25 行目）が 字に 重なる。
  前は 背景を 色 2 で 塗っていたが、字の うしろに こい はいいろの 四角が 出て 英語と ちがう 見た目に なっていた。

  2 行の 描く所（0x82731C8 を 呼ぶ 前の 8 バイト：0xF8368 1 行目・0xF8398 2 行目）を hook して、
    1. 色 [0, 2, 2]（背景 すけ・字と かげ を ふちの色）で x−1・x+1・y−1・y+1 に 4 回（速さは 0xFF＝すぐ 描く。
       2 つ目の 呼び出し元 0x80F85C4 は 速さ 3 で、そのままだと 次の 呼び出しで 前の 文が 消される）
    2. もとの色（[0, 1, 2]）で その場所に 1 回
  描く。字の 背景（色 0）は 窓に 書かれない（CopyGlyphToWindow は 0 でない 点だけ 書く）ので、前に 描いた ふちは 消えない。
  ふちが 帯の 中に 入るよう、1 行目の y を 0 → 1、2 行目を 11 → 13 にする（hook の 中で r3 に 入れる）。
  1 行目は スプライトの 51 ドット目までしか 写されないので、x を 7 → 1 に して 6 字（名前 5 字＋「の」）入るようにする。
"""
import struct

ATP4 = 0x2731C8


def _bl_target(src, at):
    h1, h2 = struct.unpack_from('<HH', src, at)
    if h1 >> 11 != 0b11110 or h2 >> 11 != 0b11111:
        return None
    off = ((h1 & 0x7FF) << 12) | ((h2 & 0x7FF) << 1)
    if off & 0x400000:
        off -= 0x800000
    return at + 4 + off


def _stub(pre, y, ret):
    """pre（hook で 消した 命令）の あと y を r3 に 入れ、ふちどりで 描いて ret（Thumb）へ もどる。
    ここに 来たとき スタックは 呼ぶ がわの まま（ATP4 の 引数 [sp]〜[sp+0x10]）"""
    return pre + """
    movs r3, #%d
    push {r4, r5, r6, r7}
    mov r4, r8
    push {r4}
    sub sp, #0x14
    ldr r4, =0x%X
    mov r8, r4
    movs r4, r0
    movs r5, r1
    movs r6, r2
    movs r7, r3
    ldr r0, [sp, #0x28]
    str r0, [sp, #0]
    ldr r0, [sp, #0x2C]
    str r0, [sp, #4]
    ldr r0, =OUTLINE
    str r0, [sp, #8]
    movs r0, #0xFF
    str r0, [sp, #0xC]
    ldr r0, [sp, #0x38]
    str r0, [sp, #0x10]
    movs r0, r4
    movs r1, r5
    subs r2, r6, #1
    movs r3, r7
    bl call_atp
    movs r0, r4
    movs r1, r5
    adds r2, r6, #1
    movs r3, r7
    bl call_atp
    movs r0, r4
    movs r1, r5
    movs r2, r6
    subs r3, r7, #1
    bl call_atp
    movs r0, r4
    movs r1, r5
    movs r2, r6
    adds r3, r7, #1
    bl call_atp
    ldr r0, [sp, #0x30]
    str r0, [sp, #8]
    ldr r0, [sp, #0x34]
    str r0, [sp, #0xC]
    movs r0, r4
    movs r1, r5
    movs r2, r6
    movs r3, r7
    bl call_atp
    add sp, #0x14
    pop {r4}
    mov r8, r4
    pop {r4, r5, r6, r7}
    ldr r3, =0x%X
    bx r3
call_atp:
    bx r8
    .ltorg
""" % (y, 0x08000001 + ATP4, 0x08000001 + ret)


def patch(r, alloc_raw, tw):
    src = r.src
    calls = (0xF8370, 0xF83A0)
    for at in calls:
        assert _bl_target(src, at) == ATP4, hex(at)
    # 色（0x567AE0 の 表の +8 の 語を ここで 読むだけ：0xF835C ldr r7,[r3,#8]）
    assert struct.unpack_from('<I', src, 0xF83D4)[0] == 0x08567AE0 and src[0x567AE8:0x567AEC] == b'\x00\x01\x02\x00'
    assert src[0xF835C:0xF835E] == b'\x9f\x68'
    # 0x82731C8 の 色は ポインタ では なく 1 語に つめた 値（下の バイトから 背景・字・かげ。もとは 0x567AE8 の 語 0x00020100）
    outline = 0x00020200
    # 1 行目：0xF8368〜0xF836F（str r4,[sp,#0xc] ; str r7,[sp,#8] ; str r5,[sp,#4] ; str r5,[sp]）を hook、y ＝ 1、0xF8374 へ
    pre1 = "    str r4, [sp, #0xc]\n    str r7, [sp, #8]\n    str r5, [sp, #4]\n    str r5, [sp]\n"
    r.hook(0xF8368, bytes.fromhex('0394029701950095'), _stub(pre1, 1, 0xF8374).replace('OUTLINE', '0x%X' % outline))
    # 1 行目の x 7 → 1：帯の 1 行目は スプライトの 51 ドット目までしか 写されないので、日本語の字（8 ドット）では
    # 「レックウザの」の「の」が 切れていた。1 に すると 名前 5 字＋「の」（48 ドット）と ふちが 入る
    r.put(0xF8364, b'\x01\x22', b'\x07\x22')
    # 2 行目：0xF8398〜0xF839F（str r7,[sp,#8] ; str r5,[sp,#4] ; str r5,[sp] ; adds r2,#0x17）を hook、y ＝ 13、0xF83A4 へ
    pre2 = "    str r7, [sp, #8]\n    str r5, [sp, #4]\n    str r5, [sp]\n    adds r2, #0x17\n"
    r.hook(0xF8398, bytes.fromhex('0297019500951732'), _stub(pre2, 13, 0xF83A4).replace('OUTLINE', '0x%X' % outline))
