"""タイトル画面の「Pokémon」の ロゴを「ポケットモンスター」に かえる（build.py から patch(r, alloc_raw, tw) を呼ぶ）。Journey v1.0.4 用

タイトル画面の ロゴは BG0（256 色、文字 0x6000000・マップ 0x600F800、32×32）の 1 枚の絵で、「Pokémon」「™」「JOURNEY」が いっしょ。
0x80783D0 からの 読みこみ：LoadPalette(0x091BF75C, 0, 0xA0)（パレット 0〜79）、
DecompressAndCopyTileDataToVram(0, 0x091BDFD8, …)（文字）、DecompressAndCopyTileDataToVram(0, 0x091BDF40, …, 1)（マップ）。
定数は 0x27853C・0x278540・0x278544 の 3 つだけ（ほかから 読まれない）。
tools_ja/gfx/title_logo.png（256×128、80 色の パレットつき。make_title_logo.py で 見本の 画像
tools_ja/gfx/title_mockup.jpg から 作った「ポケットモンスター」と もとの「JOURNEY」）を 8bpp の 文字と マップに して（同じ 文字・うらがえしは まとめる）、
LZ77 で 置いて 3 つの 定数を 付けかえる。光が 走るのは OBJ ウィンドウで BG0 を 明るくする しくみなので そのまま 合う。
パレットの 大きさ（80 色）・文字の 場所（BG3 の 文字は 0x6008000 から＝ 512 文字まで）は かわらない"""
import os, struct, zlib
from lz77 import compress

PNG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gfx', 'title_logo.png')
LIT = 0x27853C                       # パレット・文字・マップの 定数
OLD = (0x091BF75C, 0x091BDFD8, 0x091BDF40)
PAL_LOAD = (0x2783D0, b'\xa0\x22')   # movs r2, #0xA0（パレット 80 色）
NCOL = 80
MAX_TILES = 512


def read_png(path):
    """8 ビットの パレットつき PNG（まじわりなし）を 読む → (幅, 高さ, 画素の bytes, [(r,g,b)])"""
    d = open(path, 'rb').read()
    assert d[:8] == b'\x89PNG\r\n\x1a\n'
    i, idat, pal = 8, b'', []
    while i < len(d):
        n, t = struct.unpack('>I4s', d[i:i + 8])
        c = d[i + 8:i + 8 + n]
        if t == b'IHDR':
            w, h, bd, ct, _, _, il = struct.unpack('>IIBBBBB', c)
            assert (bd, ct, il) == (8, 3, 0), 'title_logo.png は 8 ビットの パレットつき'
        elif t == b'PLTE':
            pal = [tuple(c[j:j + 3]) for j in range(0, n, 3)]
        elif t == b'IDAT':
            idat += c
        i += 12 + n
    raw = zlib.decompress(idat)
    px, prev = bytearray(), bytearray(w)
    for y in range(h):
        f, line = raw[y * (w + 1)], bytearray(raw[y * (w + 1) + 1:(y + 1) * (w + 1)])
        for x in range(w):
            a = line[x - 1] if x else 0
            b = prev[x]
            c = prev[x - 1] if x else 0
            if f == 1: line[x] = (line[x] + a) & 255
            elif f == 2: line[x] = (line[x] + b) & 255
            elif f == 3: line[x] = (line[x] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        px += line
        prev = line
    return w, h, bytes(px), pal


def build_gfx():
    w, h, px, pal = read_png(PNG)
    assert w == 256 and h % 8 == 0 and h <= 256 and len(pal) >= NCOL and max(px) < NCOL
    pbytes = b''.join(struct.pack('<H', (r >> 3) | (g >> 3) << 5 | (b >> 3) << 10) for r, g, b in pal[:NCOL])
    assert pbytes[:2] == b'\0\0', '0 番は もとと 同じ 0x0000（うしろの 色）'
    tiles, seen, tmap = [bytes(64)], {bytes(64): 0}, [0] * 1024
    for ty in range(h // 8):
        for tx in range(32):
            t = bytes(px[(ty * 8 + y) * w + tx * 8 + x] for y in range(8) for x in range(8))
            rows = [t[y * 8:y * 8 + 8] for y in range(8)]
            found = None
            for fl, cand in ((0, t), (0x400, b''.join(r[::-1] for r in rows)),
                             (0x800, b''.join(rows[::-1])), (0xC00, b''.join(r[::-1] for r in rows[::-1]))):
                if cand in seen:
                    found = seen[cand] | fl
                    break
            if found is None:
                seen[t] = found = len(tiles)
                tiles.append(t)
            tmap[ty * 32 + tx] = found
    assert len(tiles) <= MAX_TILES, '文字が 多すぎる %d' % len(tiles)
    return pbytes, b''.join(tiles), struct.pack('<1024H', *tmap), len(tiles)


def patch(r, alloc_raw, tw):
    assert bytes(r.src[LIT:LIT + 12]) == struct.pack('<3I', *OLD), 'タイトル画面の ロゴの 定数が ちがう'
    assert bytes(r.src[PAL_LOAD[0]:PAL_LOAD[0] + 2]) == PAL_LOAD[1]
    pbytes, tiles, tmap, n = build_gfx()
    new = (alloc_raw(tw, pbytes), alloc_raw(tw, compress(tiles)), alloc_raw(tw, compress(tmap)))
    r.put(LIT, struct.pack('<3I', *(0x08000000 + a for a in new)), struct.pack('<3I', *OLD))
    return n
