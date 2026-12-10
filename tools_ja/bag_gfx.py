"""バッグの「きのみ」「わざマシン」のポケットの左上の「SEL INFO」の札を「SEL データ」にする。

札はスプライトではなく BG2 の字の絵（バッグの BG の字の絵、tANS で圧縮、0xFA9F8C（v1.0.1 は 0x1079654）、
展開して 0x2000 = 256 枚、指しているのは 0x24A86C の 1 か所）の 0xB0〜0xB8 番（3x3 枚 = 24x24 ドット）。この 2 つのポケットのときだけ、
ゲームが配置図の 0〜2 行・10〜12 列にこの 9 枚を並べる。
SELECT をおすと、下の説明のまどが かわる（きのみ：あじ・おおきさ・かたさ、
わざマシン：せつめい → タイプ・いりょく・PP・めいちゅう → コンテストの せつめい）。

絵（色は BG の 0 番の パレット）：地は黒（5）。上の 4〜10 行目に白（4）の丸い札に黒い字の「SEL」
（SELECT ボタンの しるし）。下の 15〜19 行目に白い字（かげなし）の「INFO」。
SEL の札はそのまま残し、11〜23 行目を黒でぬって、白い字で「データ」と描く（横 24 ドットなので 3 字まで。
「せつめい」「きりかえ」は 4 字で入らない）。濁点が SEL の札にくっつかないように、字の絵の 4〜10 行目を
14〜20 行目に置く（濁点は 12・13 行目）。字の間は 7 ドット（8 だと左右のはしまで字がついて見にくい）。

ついでに 2 つ（patch の中でいっしょにする）:
・たたかいの てもちの画面（いれかえ など）の右の わざの一覧：名前を まど の x=10 から書き、右の x=72 あたりに
  タイプの しるしがある。英語は名前の はばが 62 ドットまでになるように字体をえらんでいる
  （v1.0.4 は 0x825510E の GetFontIdToFit(名前, 字体, 0, 62)）が、
  日本語の字は どの字体でも 8 ドットなので、8 字の「だんがいのつるぎ」（64 ドット）が しるしに かかる。
  → 名前を書く前（0x8255120：ldr r3,=色−0x3F ; adds r3,#0x3F ; ands r1,r0（字体）; movs r2,#10（x））に
    字の数 n を数え（名前は r9）、x = 70 − 8n（10 より大きければ 10、2 より小さければ 2）にする。
    7 字までは今までどおり x=10、8 字は x=6。
・日本語の小さいフォント（0x74D63C（v1.0.1 は 0x10BEC34）、2bpp、能力の画面の わざの名前 など）の小さい「ョ」（0x86）の字は
  左の 0〜4 列（字 0〜3・かげ 4）にあり、ほかの小さい字（ャ・ュ・ょ など 0〜5 列）より 1 ドット左に よっている。
  そのため「ガリョウテンセイ」の ョ と ウ の間が あいて見える。→ ョ の絵を 1 ドット右へ（1〜5 列）。

build.py から（more_gfx.patch などの後に）:
    import bag_gfx
    print('バッグの SEL INFO・てもちの画面の長いわざの名前・小さいョ （%d）' % bag_gfx.patch(r, enc, alloc_raw, tw))
"""
import struct
import sprite_text as S

SRC = 0xFA9F8C           # バッグの BG2 の字の絵（tANS）
SIZE = 0x2000
SLOT = 0x24A86C          # 指している所
HEADER = bytes.fromhex('0680540a')
FIRST = 0xB0             # SEL INFO の 9 枚
BLACK, WHITE = 5, 4

# 英語版の 24x24 の絵（確かめ用）
EXPECT = [
    '555555555555555555555555',
    '555555555555555555555555',
    '555555555555555555555555',
    '555555555555555555555555',
    '555555444444444444555555',
    '555554445545545444455555',
    '555554445445445444455555',
    '555554445545545444455555',
    '555554444545445444455555',
    '555554445545545544455555',
    '555555444444444444555555',
    '555555555555555555555555',
    '555555555555555555555555',
    '555555555555555555555555',
    '555555555555555555555555',
    '555544454554544455445555',
    '555554554454545554554555',
    '555554554544544554554555',
    '555554554554545554554555',
    '555544454554545555445555',
    '555555555555555555555555',
    '555555555555555555555555',
    '555555555555555555555555',
    '555555555555555555555555',
]


PARTY_MOVE_X = 0x255120                     # ldr r3,=色−0x3F ; adds r3,#0x3F ; ands r1,r0 ; movs r2,#10（x）
PARTY_MOVE_X_EN = bytes.fromhex('484b3f3301400a22')
PARTY_COLORS = 0x255244                     # ldr r3 の先（0x08FAAD4C。＋0x3F の 0x8FAAD8B が 色の表）
PARTY_NAME_EN = bytes.fromhex('07983e23002200218146')   # 0x8255104：ldr r0,[sp,#0x1C] ; movs r3,#0x3E ; movs r2,#0 ; movs r1,#0 ; mov r9,r0（名前）
FONT = 0x74D63C
SMALL_YO = 0x86
SMALL_YO_EN = (bytes.fromhex('000000000000000000000000805580a9'), bytes.fromhex('805580a9805580aa0000000000000000'))


def patch_party_move_x(r):
    """手持ちの画面の わざの名前の x を 字の数で決める（8 字以上は左へ）"""
    if bytes(r.src[PARTY_MOVE_X:PARTY_MOVE_X + 8]) != PARTY_MOVE_X_EN or \
            bytes(r.src[0x255104:0x255104 + len(PARTY_NAME_EN)]) != PARTY_NAME_EN:
        print('  bag_gfx: 手持ちの画面の わざの名前の所が英語版とちがうので書かない')
        return 0
    colors = struct.unpack_from('<I', r.src, PARTY_COLORS)[0] + 0x3F
    #   もどり先（0x8255128）は str r3,[sp]（r3 ＝ 色）; ldr r0,[sp,#0xC] ; movs r3,#1 ; bl … なので、
    #   とび先に r0 を使い、r3 に 色を入れて もどる
    r.hook(PARTY_MOVE_X, PARTY_MOVE_X_EN, '''
        ands r1, r0                 @ r1 = 字体
        mov r0, r9                  @ r9 = わざの名前
        movs r2, #0
    1:
        ldrb r3, [r0, r2]
        cmp r3, #0xFF
        beq 2f
        adds r2, #1
        b 1b
    2:
        lsls r2, r2, #3
        movs r3, #70
        subs r2, r3, r2             @ x = 70 - 8n
        cmp r2, #10
        ble 3f
        movs r2, #10
    3:
        cmp r2, #2
        bge 4f
        movs r2, #2
    4:
        ldr r3, =0x%X
        ldr r0, =RET
        bx r0
        .ltorg
    ''' % colors)
    return 1


def patch_small_yo(r):
    """小さいフォントの「ョ」を 1 ドット右へ"""
    top = FONT + 0x200 * (SMALL_YO >> 4) + 0x10 * (SMALL_YO & 15)
    halves = (top, top + 0x100)
    if tuple(bytes(r.src[h:h + 16]) for h in halves) != SMALL_YO_EN:
        print('  bag_gfx: 小さいフォントの ョ が英語版とちがうので書かない')
        return 0
    for h in halves:
        for y in range(8):
            v = struct.unpack_from('<H', r.src, h + 2 * y)[0]
            assert v & 3 == 0                       # 7 列目は あいている
            r.put(h + 2 * y, struct.pack('<H', v >> 2))
    return 1


def patch(r, enc, alloc_raw, tw, word='データ'):
    n = patch_party_move_x(r) + patch_small_yo(r)
    return n + patch_sel_info(r, enc, alloc_raw, tw, word)


def patch_sel_info(r, enc, alloc_raw, tw, word='データ'):
    d, src = r.d, r.src
    if bytes(src[SRC:SRC + 4]) != HEADER or struct.unpack_from('<I', src, SLOT)[0] != 0x08000000 + SRC:
        print('  bag_gfx: バッグの字の絵が英語版とちがうので書かない')
        return 0

    def edit(buf):
        px = S.get(buf, FIRST, 3, 3)
        if [''.join('%X' % v for v in row) for row in px] != EXPECT:
            raise SystemExit('bag_gfx: SEL INFO の絵が英語版とちがう')
        # 11〜23 行目（INFO）を黒でぬり、字の絵の上の端を 10 行目に（濁点 12・13、字 14〜20 行目）
        S.text(px, d, list(enc(word)), 0, 23, 11, 23, 10, WHITE, None, bg=BLACK, align='center', adv=7)
        S.put(buf, FIRST, 3, 3, px)
    return S.replace(r, alloc_raw, tw, SRC, SIZE, edit)
