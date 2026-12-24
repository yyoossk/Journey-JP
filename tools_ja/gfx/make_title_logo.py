"""タイトル画面の ロゴの絵（tools_ja/gfx/title_logo.png）を 作る。build には 入らない（できた PNG を title_logo.py が 使う）
  python3 tools_ja/gfx/make_title_logo.py
- 日本版 ファイアレッド（roms/fr_jp_rev0.gba）の タイトル画面の BG0（「ポケットモンスター」の ロゴ）と、
  Journey v1.0.4（roms/journey_v104.gba）の BG0（「Pokémon」「JOURNEY」「™」）を テスト道具で 画面から とる
- ファイアレッドの「ポケットモンスター」だけを 切りだす：下の「Pokémon」の 板と「ファイアレッド」が かさなる 所は、
  字の まわりの 白い ふち（字から 4 ドット）を 作りなおして とじる（ポ の 左の とげ・ー の 右の とげ は もとの まま）
- 色を かえる：字は 上が 黄色・下が だいだい（行ごとの 6 だん。もとの ほのおの もようは つかわない）、字の ふちは こい あい色、
  白い ふちは 白、外の ふちは 青
- Journey の「JOURNEY」は そのまま（「Pokémon」と「™」は 消す）。カタカナの ロゴは「JOURNEY」の すぐ上の まん中
- 色は 80 色まで（もとの ロゴの パレット 0〜79 と 同じ 大きさ）。0 番は すきとおる（もとの 0x0000）"""
import os, sys, struct, colorsys
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools_ja', 'harness'))
from gba import GBA

OUT = os.path.join(ROOT, 'tools_ja', 'gfx', 'title_logo.png')
LET = set(range(18, 35)) | {36, 37, 38}       # ファイアレッドの ロゴで 字（ほのおの 色と 字の ふち）の 色の 番号
BOTTOM = 74                                   # カタカナの ロゴの いちばん下（「JOURNEY」は 75 から）
GRAD = (34, 66)                               # 字の 色を 黄色 → だいだい に する 行の はば


def grab(rom, frames, sav):
    """タイトル画面の BG0（8bpp、文字 0x6000000、マップ 0x600F800）を 番号の 絵（256×256）と パレットに"""
    g = GBA(rom, sav=sav)
    g.run(frames)
    v = g.read(0x06000000, 0x10000)
    p = struct.unpack('<256H', g.read(0x05000000, 0x200))
    g.close()
    m = struct.unpack('<1024H', v[0xF800:0x10000])
    a = np.zeros((256, 256), np.uint8)
    for ty in range(32):
        for tx in range(32):
            e = m[ty * 32 + tx]
            t = np.frombuffer(v[(e & 0x3FF) * 64:(e & 0x3FF) * 64 + 64], np.uint8).reshape(8, 8)
            if e & 0x400: t = t[:, ::-1]
            if e & 0x800: t = t[::-1]
            a[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8] = t
    return a, [((c & 31) << 3, (c >> 5 & 31) << 3, (c >> 10 & 31) << 3) for c in p]


def katakana(fr):
    """ファイアレッドの ロゴから「ポケットモンスター」だけを とりだした 番号の 絵"""
    H, W = fr.shape
    yy, xx = np.mgrid[0:H, 0:W]
    area = (xx >= 8) & (xx <= 192) & (yy >= 88) & (yy <= 140)
    # これより下は 板と かさなるので 作りなおす（ポ の 左の とげ は 128、ー の 右の とげ は 123 まで もとの まま）
    yc = np.where(xx >= 150, 123, np.where(xx < 19, 128, 117))
    lab, n = ndimage.label(np.isin(fr, list(LET)) & area & ~((yy >= 123) & (xx >= 150)), structure=np.ones((3, 3)))
    sz = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
    letters = np.isin(lab, [i + 1 for i in range(n) if sz[i] >= 12])     # ふちの とげに まじる 小さな 点は のぞく
    low = yy >= yc
    top = (fr > 0) & area & ~low
    R = 4
    dist = ndimage.distance_transform_edt(~letters)
    S = (dist <= R + 0.5) | top
    k = 7
    yk, xk = np.mgrid[-k:k + 1, -k:k + 1]
    S = ndimage.binary_closing(np.pad(S, k + 1), structure=(xk * xk + yk * yk) <= k * k)[k + 1:-k - 1, k + 1:-k - 1]
    S = ndimage.binary_fill_holes(S)
    Sl = S & low
    de = ndimage.distance_transform_edt(Sl | ~low)
    out = np.zeros_like(fr)
    out[top] = fr[top]
    m = Sl & ~letters
    out[m] = 39                       # 白
    out[m & (de <= 2.5)] = 8          # 下の ふちの かげ
    out[m & (de <= 1.5)] = 5
    out[letters & low] = fr[letters & low]
    ring = ndimage.binary_dilation(S | letters, structure=np.ones((3, 3))) & ~(S | letters) & low
    out[ring & (out == 0)] = 43       # 外の ふち
    return out


def q(c): return tuple(min(248, max(0, int(round(v)))) // 8 * 8 for v in c)
def lerp(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def recolor(rgb, i, y):
    """y は できあがりの 行（字の 中の 色を 上から 下へ 黄色 → だいだい に する）"""
    r, g, b = rgb
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    L = 0.3 * r + 0.59 * g + 0.11 * b
    if i in LET:
        if v < 0.33 or s < 0.35:      # 字の ふち → こい あい色
            return q(lerp((16, 16, 72), (64, 64, 160), min(1, L / 90)))
        if v < 0.7:                   # 字の 中の かげ → こい だいだい
            return q((176, 72, 16)) if v >= 0.5 else q((120, 48, 16))
        t = min(1, max(0, (y - GRAD[0]) / (GRAD[1] - GRAD[0])))
        t = round(t * 5) / 5          # 6 だんの 色
        return q(lerp((248, 240, 64), (240, 120, 24), t))
    if L >= 150:                      # 白い ふち
        return q((L * 0.94 + 14, L * 0.97 + 8, 248))
    if L >= 100:
        return q((112, 144, 240))
    t = L / 100                       # こい 灰色・黒の ふち → 青
    return q(lerp((16, 16, 104), (56, 72, 216), t))


def main():
    os.makedirs('/tmp/title_logo_gen', exist_ok=True)
    fr, FP = grab(os.path.join(ROOT, 'roms', 'fr_jp_rev0.gba'), 2000, '/tmp/title_logo_gen/fr.sav')
    jy, JP = grab(os.path.join(ROOT, 'roms', 'journey_v104.gba'), 1000, '/tmp/title_logo_gen/jy.sav')
    k = katakana(fr)
    ys, xs = np.nonzero(k)
    dy = BOTTOM - ys.max()
    dx = 120 - (xs.min() + xs.max() + 1) // 2
    img = {}
    for y, x in zip(ys, xs):
        img[(y + dy, x + dx)] = recolor(FP[k[y, x]], int(k[y, x]), y + dy)
    yy, xx = np.mgrid[0:256, 0:256]
    keep = (jy > 0) & ((yy >= 76) | ((yy == 75) & (jy == 7)))      # 「JOURNEY」だけ（「Pokémon」「™」は 75 より上）
    for y, x in zip(*np.nonzero(keep)):
        assert (y, x) not in img
        img[(y, x)] = JP[jy[y, x]]
    cols = sorted(set(img.values()), key=lambda c: (0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2], c))
    assert len(cols) <= 79, len(cols)
    idx = {c: i + 1 for i, c in enumerate(cols)}
    a = np.zeros((128, 256), np.uint8)
    for (y, x), c in img.items():
        a[y, x] = idx[c]
    im = Image.fromarray(a, 'P')
    pal = [(0, 0, 0)] + cols + [(0, 0, 0)] * (80 - 1 - len(cols))
    im.putpalette([v for c in pal for v in c])
    im.save(OUT, optimize=False)
    print('%s  %d 色  カタカナ x %d〜%d y %d〜%d' % (OUT, len(cols), xs.min() + dx, xs.max() + dx, ys.min() + dy, ys.max() + dy))


if __name__ == '__main__':
    main()
