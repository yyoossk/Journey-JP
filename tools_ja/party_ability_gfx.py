"""手持ちの画面（たたかいの中の「いれかえ」など）の右の「Ability」の見出しを「とくせい」にする。

「Ability」は文ではなく、手持ちの画面の BG の字の絵（tANS で圧縮、0xFACAD8、展開して 0x1000 バイト、
指しているのは 0x2560A4 の 1 か所。アドレスは Journey v1.0.4）の中に絵として描いてある。灰色の帯（13 字の絵 × 2 行）は、ゲームが
この字の絵の 0x46（上の地）・0x4C（下の地）と、字の所 上 0x47〜0x4B・下 0x4D〜0x51 を並べて作る。
そこで展開した絵の 0x47〜0x4B・0x4D〜0x51（40x16 ドット）を描きなおし、LZ77 で入れなおして付けかえる。
色は元の字と同じ：地 D、字 1、かげ E。いちばん下の行（0 の区切り線）は残す。

build.py から（dex_gfx.patch などの後に）:
    import party_ability_gfx
    print('手持ちの画面の Ability （指している所 %d）' % party_ability_gfx.patch(r, enc, alloc_raw, tw))
"""
import sprite_text as S

SRC = 0xFACAD8           # 手持ちの画面の BG の字の絵（tANS。v1.0.1 では 0x107B6D4）
SIZE = 0x1000
TOP, BOTTOM = 0x47, 0x4D  # 字の所（5 枚ずつ）
BG, FG, SHADOW = 0xD, 0x1, 0xE


def patch(r, enc, alloc_raw, tw, word='とくせい'):
    d = r.d

    def edit(buf):
        px = S.get(buf, TOP, 5, 1) + S.get(buf, BOTTOM, 5, 1)       # 40x16
        # 0〜14 行目を地でぬって字を描く（15 行目は区切り線なので残す）。字の絵は 3〜12 行目に（英語は 4〜12）
        S.text(px, d, list(enc(word)), 0, 39, 0, 14, 1, FG, SHADOW, bg=BG, align='center')
        S.put(buf, TOP, 5, 1, px[:8])
        S.put(buf, BOTTOM, 5, 1, px[8:])
    return S.replace(r, alloc_raw, tw, SRC, SIZE, edit)
