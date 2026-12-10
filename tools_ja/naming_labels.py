# 名前入力のページ名の画像（24×8、4bpp）を「かな」「カナ」「ABC」に描きかえる
# 色：文字 1、かげ・背景はページごとの元の色
GLYPHS = {
    'か': ['.1....', '11111.', '.1.1.1', '.1.1..', '1..1.1', '1..1..', '..11..'],
    'な': ['.1....', '111.1.', '.1...1', '1..1..', '..111.', '.1.1.1', '..11..'],
    'カ': ['.1....', '11111.', '.1..1.', '.1..1.', '1...1.', '1...1.', '...11.'],
    'ナ': ['..1...', '111111', '..1...', '..1...', '.1....', '.1....', '1.....'],
    'A': ['.11.', '1..1', '1..1', '1111', '1..1', '1..1', '1..1'],
    'B': ['111.', '1..1', '1..1', '111.', '1..1', '1..1', '111.'],
    'C': ['.11.', '1..1', '1...', '1...', '1...', '1..1', '.11.'],
}
# アドレスは Journey v1.0.4（中身は v1.0.1 の 0xFBDF40・0xFBDEA0・0xFBDE00 と同じ。指すのは 0x981A9C〜0x981AAC の表）
LABELS = {
    0x7BA680: ('かな', 7, 6, 1, True),    # UPPER のページへ切りかえるボタン（今はひらがな）。この画像だけ 1=文字・6=ふち・7=背景
    0x7BA5E0: ('カナ', 9, 8, 1, False),
    0x7BA540: ('ABC', 0xB, 0xA, 1, False),
}


def bitmap(text, bg, shadow, fg, outline=False):
    w = sum(len(GLYPHS[c][0]) + 1 for c in text) - 1
    px = [[bg] * 24 for _ in range(8)]
    x0 = (24 - w) // 2
    x = x0
    for c in text:
        g = GLYPHS[c]
        for y, row in enumerate(g):
            for i, ch in enumerate(row):
                if ch == '1':
                    px[y][x + i] = fg
        x += len(g[0]) + 1
    if outline:
        src = [row[:] for row in px]
        for y in range(8):
            for x in range(24):
                if src[y][x] == bg and any(0 <= y + dy < 8 and 0 <= x + dx < 24 and src[y + dy][x + dx] == fg
                                           for dy in (-1, 0, 1) for dx in (-1, 0, 1)):
                    px[y][x] = shadow
        return px
    for y in range(7, -1, -1):
        for x in range(23, -1, -1):
            if px[y][x] == bg and y > 0 and x > 0 and px[y - 1][x - 1] == fg:
                px[y][x] = shadow
    return px


def tiles(px):
    out = bytearray()
    for t in range(3):
        for y in range(8):
            for x in range(0, 8, 2):
                out.append(px[y][t * 8 + x] | px[y][t * 8 + x + 1] << 4)
    return bytes(out)


# 英語版の絵の先頭 16 バイト（ちがう ROM には書かない）
EN_HEAD = {
    0x7BA680: bytes.fromhex('61171611611716666117167661171676'),
    0x7BA5E0: bytes.fromhex('19989999199899991998119819188881'),
    0x7BA540: bytes.fromhex('bbbbbbbbbbbb1bba1ba111a1a11a1aaa'),
}


def patch(r):
    for off, (text, bg, sh, fg, ol) in LABELS.items():
        if bytes(r.src[off:off + 16]) != EN_HEAD[off]:
            raise SystemExit('naming_labels: 英語版とちがう %07X' % off)
        r.put(off, tiles(bitmap(text, bg, sh, fg, ol)), bytes(r.src[off:off + 96]))
