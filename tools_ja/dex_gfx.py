"""ずかん（HGSS ふう）の絵の中の英語を日本語に。"""
import sprite_text as S

# ずかんの一覧の右の箱（OBJ の絵 0x11FC568 と 0x11FC1C0。2 つは同じ並び）
SHEETS = (0x11FC568, 0x11FC1C0)


def patch(r, enc, alloc_raw, tw):
    d = r.d

    def edit(buf):
        # SEEN（64x32、字の絵 64〜）・OWN（96〜）：字は 16〜55、6〜13 行目。右に数字のスプライト
        for start, word in ((64, 'みつけた'), (96, 'つかまえた')):
            px = S.get(buf, start, 8, 4)
            S.text(px, d, enc(word), 14, 55, 4, 15, 4, 0xF, 4)
            S.put(buf, start, 8, 4, px)
        # HOENN（32x16、160〜）・NATIONAL（168〜）：字は 4〜11 行目、12・13 行目は下線
        for start, word in ((160, 'カントー'), (168, 'ぜんこく')):
            px = S.get(buf, start, 4, 2)
            S.text(px, d, enc(word), 0, 31, 2, 11, 0, 0xF, 4, align='center')
            S.put(buf, start, 4, 2, px)
    n = sum(S.replace(r, alloc_raw, tw, src, 0x2000, edit) for src in SHEETS)
    # 一覧の右下の能力の見出し HP AT DE SA SD SP は、すぐ右に棒が描かれ 2 字の幅がないので英語のまま
    return n
