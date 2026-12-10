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
            S.text(px, d, enc(word), 16, 55, 4, 15, 2, 0xF, 4, adv=7)  # 英語と同じ 6〜13 行目に（下にはみ出すと次の見出しに重なる）
            S.put(buf, start, 8, 4, px)
        # HOENN（32x16、160〜）・NATIONAL（168〜）：字は 4〜11 行目、12・13 行目は下線
        for start, word in ((160, 'カントー'), (168, 'ぜんこく')):
            px = S.get(buf, start, 4, 2)
            S.text(px, d, enc(word), 0, 31, 2, 11, 0, 0xF, 4, align='center')
            S.put(buf, start, 4, 2, px)
    n = sum(S.replace(r, alloc_raw, tw, src, 0x2000, edit) for src in SHEETS)
    # 一覧の右下の能力の見出し HP AT DE SA SD SP は、すぐ右に棒が描かれ 2 字の幅がないので英語のまま
    return n


def bg_text(d, codes, px, x0, x1, y0, y1, ytop, fg, shadow, erase, bgrow, adv=None, align='center'):
    """px の x0..x1・y0..y1 で erase の色を bgrow(y) の色にし、codes を真ん中に描く"""
    from summary_labels import glyph
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if px[y][x] in erase:
                px[y][x] = bgrow(y)
    w = x1 - x0 + 1
    n = len(codes)
    if adv is None:
        adv = 8 if 8 * (n - 1) + 7 <= w else (7 if 7 * (n - 1) + 7 <= w else 6)
    left = x0 + (w - (adv * (n - 1) + 7)) // 2 if align == 'center' else x0
    for i, c in enumerate(codes):
        g = glyph(d, c)
        for gy in range(16):
            y = gy + ytop
            if not (y0 <= y <= y1):
                continue
            for gx in range(8):
                x = left + adv * i + gx
                if g[gy][gx] and x0 <= x <= x1:
                    if g[gy][gx] == 1:
                        px[y][x] = fg
                    elif shadow is not None and px[y][x] != fg:
                        px[y][x] = shadow


def patch_bg(r, enc, alloc_raw, tw):
    import bg_relabel
    d = r.d
    # 一覧の下の START→MENU・SELECT→SEARCH（字の絵 0x11FC930、配置図 0x11FAAC8 の 17〜19 行・14〜23 列）
    def menu_search(px):
        bgrow = lambda y: 4 if y == 16 else 1
        bg_text(d, enc('メニュー'), px, 4, 27, 14, 23, 10, 0xF, 4, (0xF, 4), bgrow, adv=6)
        bg_text(d, enc('けんさく'), px, 37, 76, 14, 23, 10, 0xF, 4, (0xF, 4), bgrow, adv=7)
    # START のメニュー（配置図 0x11FAC88 の 1〜8 行・18〜28 列、1 つ 2 行）
    def item(word):
        return lambda px: bg_text(d, enc(word), px, 0, 87, 2, 13, 1, 0xF, 3, set(range(16)) - {1}, lambda y: 1, adv=8, align='left')
    menu = [(18, 1 + 2 * k, 11, 2, item(w)) for k, w in
            enumerate(['いちらんに もどる', 'いちばん うえ', 'いちばん した', 'ずかんを とじる'])]
    return bg_relabel.relabel(r, alloc_raw, tw, 0x11FC930,
                              {0x11FAAC8: [(14, 17, 10, 3, menu_search)], 0x11FAC88: menu})


def pill(d, enc, word, x0, x1, y0, y1, fg=3, border=6):
    """丸い札の字を日本語に。地の色・かげの色は札の中の色の数から決める。字の行は元の字の真ん中に合わせる"""
    def fn(px):
        rows = [y for y in range(y0, y1 + 1) if any(px[y][x] == fg for x in range(x0, x1 + 1))]
        if not rows:
            return
        from collections import Counter
        cnt = Counter(px[y][x] for y in rows for x in range(x0, x1 + 1) if px[y][x] not in (fg, border))
        mc = cnt.most_common(2)
        fill = mc[0][0]
        shadow = mc[1][0] if len(mc) > 1 else None
        mid = (rows[0] + rows[-1] + 1) / 2
        ytop = int(round(mid - 7))
        bg_text(d, enc(word), px, x0, x1, rows[0] - 1, rows[-1] + 1, ytop, fg, shadow,
                (fg, shadow) if shadow is not None else (fg,), lambda y: fill)
    return fn


def patch_search(r, enc, alloc_raw, tw):
    import bg_relabel
    d = r.d
    regions = [
        (0, 0, 18, 2, lambda px: [pill(d, enc, w, a, b, 2, 13)(px) for w, a, b in
                                  (('けんさく', 5, 34), ('きりかえ', 53, 82), ('やめる', 101, 130))]),
    ]
    for k, w in enumerate(['なまえ', 'いろ', 'タイプ', 'ならび', 'モード', 'けってい']):
        regions.append((0, 2 + 2 * k, 5, 2, pill(d, enc, w, 4, 35, 1, 14)))
    spec = {m: regions for m in (0x11FA09C, 0x11FA228, 0xFF4DD4)}
    return bg_relabel.relabel(r, alloc_raw, tw, 0x11FAD28, spec)
