"""タイトル画面の ロゴの絵（tools_ja/gfx/title_logo.png）を 作る。build には 入らない（できた PNG を title_logo.py が 使う）
  python3 tools_ja/gfx/make_title_logo.py
- もとは 見本の 画像 tools_ja/gfx/title_mockup.jpg（240×160 の 画面を 5.2 倍に した JPEG。ずれ なし：
  「JOURNEY」・イーブイ・©2026 STREY が 今の 画面と ぴったり 合う 大きさと 位置）
- 見本を 1 ドットずつ（5.2×5.2 の 内がわの まん中の 値）240×160 に もどし、ロゴの 所（x 32〜211・y 27〜74）で
  「空と ちがう 色」の いちばん 大きい かたまりを ロゴと する（空は Journey v1.0.4 の タイトル画面で BG0 を 消して とる）
- 1 ドットずつ いちばん 近い 色の しゅるいに わける：
  K こい あい（外の ふち）・B 青（外の ふちの 内がわ）・L うす むらさき（白い ふちの かげ）・W 白（白い ふち）・
  O 字の ふち（こい ちゃ）・F 字の 中・H 字の 光・S 字の かげ・. すきとおる（空が 見える あな）
- 手で きめた きまりで きれいに する：
  1. まわりの 4 ドットに 同じ しゅるいが ない 点は、まわり 8 ドットで 多い しゅるいに（JPEG の ざらつきを とる・2 回）
  2. 字（O・F・H・S）の 小さな かけら（4 ドット 未満）は 白に、字の 中の 小さな あな（2 ドット 以下）は うめる
  3. 字の ふちは 1 ドット：字の 中で 上下左右に 字でない 所が ある 点は O、まわり 8 ドットが みな 字の O は 字の 中に
     （字と 字の さかいめ＝字の 中 → ふち 1〜3 ドット → 字の 中 は のこす）
  4. 字の 中：上か 左が ふちなら H、下が ふちなら S、ほかは 行ごとの 色（行 50 までは 黄色、64 で だいだい の 段）
  5. ロゴの いちばん 外の 1 ドットは K、その すぐ内がわ（上下左右）で 白・灰色だった 所は B
- Journey の「JOURNEY」は そのまま（「Pokémon」と「™」は 消す）
- 色は 80 色まで（もとの ロゴの パレット 0〜79 と 同じ 大きさ）。0 番は すきとおる（もとの 0x0000）"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import os, sys, struct
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools_ja', 'harness'))
from gba import GBA

OUT = os.path.join(ROOT, 'tools_ja', 'gfx', 'title_logo.png')
MOCK = os.path.join(ROOT, 'tools_ja', 'gfx', 'title_mockup.jpg')
SCALE = 5.2
BOX = (27, 75, 32, 212)                        # y0, y1, x0, x1（ロゴを さがす 所。「JOURNEY」は 75 から）
PROTO = {'K': [(2, 6, 27), (17, 10, 97)], 'B': [(38, 28, 146), (56, 48, 175), (83, 73, 191)],
         'L': [(117, 107, 204), (150, 159, 220)], 'G': [(197, 198, 214), (164, 152, 155)],
         'W': [(245, 244, 248), (226, 223, 229), (251, 250, 252)],
         'O': [(82, 62, 63), (92, 59, 45), (115, 101, 101)], 'S': [(152, 77, 45), (211, 94, 39)],
         'F': [(243, 133, 36), (250, 163, 36), (250, 191, 38), (251, 210, 30), (250, 220, 81), (212, 138, 64)],
         'H': [(253, 239, 105)]}
COL = {'K': (8, 8, 40), 'B': (48, 40, 168), 'L': (128, 120, 216), 'W': (248, 248, 248),
       'O': (88, 56, 48), 'H': (248, 240, 112), 'S': (208, 96, 40)}
GRAD = (50, 64, (248, 208, 32), (248, 128, 40))   # この 行の あいだを 黄色 → だいだい（2 行ずつの 段）
LETTER = 'OFHS'


def grab(rom, frames, sav, clear=False):
    """タイトル画面の BG0（8bpp、文字 0x6000000、マップ 0x600F800）を 番号の 絵（256×256）と パレットに。
    clear なら BG0 を 消した 画面（空）も かえす"""
    g = GBA(rom, sav=sav)
    g.run(frames)
    v = g.read(0x06000000, 0x10000)
    p = struct.unpack('<256H', g.read(0x05000000, 0x200))
    sky = None
    if clear:
        for a in range(0x0600F800, 0x06010000, 4): g.w32(a, 0)
        g.run(1)
        g.shot(f'{JJP_SCR}/title_logo_gen/sky.png')
        sky = np.asarray(Image.open(f'{JJP_SCR}/title_logo_gen/sky.png').convert('RGB'), float)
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
    return a, [((c & 31) << 3, (c >> 5 & 31) << 3, (c >> 10 & 31) << 3) for c in p], sky


def downscale():
    M = np.asarray(Image.open(MOCK).convert('RGB'), float)
    assert M.shape[:2] == (832, 1248)
    D = np.zeros((160, 240, 3))
    for y in range(160):
        y0, y1 = int(round(y * SCALE + 1)), int(round((y + 1) * SCALE - 1))
        for x in range(240):
            x0, x1 = int(round(x * SCALE + 1)), int(round((x + 1) * SCALE - 1))
            D[y, x] = np.median(M[y0:y1, x0:x1].reshape(-1, 3), axis=0)
    return D


def classify(D, sky):
    y0, y1, x0, x1 = BOX
    box = np.zeros(D.shape[:2], bool)
    box[y0:y1, x0:x1] = True
    m = (np.abs(D - sky).max(2) > 28) & box
    lab, n = ndimage.label(m)
    m = ndimage.binary_fill_holes(lab == 1 + np.argmax(ndimage.sum(m, lab, range(1, n + 1))))
    C = np.full(D.shape[:2], '.')
    for y, x in zip(*np.nonzero(m)):
        r, g, b = p = D[y, x]
        if b - r > 40 and g > 180 and b > 225:       # 空の 色（字の あいだの あな）
            continue
        C[y, x] = min((((p - np.array(q)) ** 2).sum(), k) for k in PROTO for q in PROTO[k])[1]
    return C


N4 = [(-1, 0), (1, 0), (0, -1), (0, 1)]
N8 = N4 + [(-1, -1), (-1, 1), (1, -1), (1, 1)]


def nb(C, y, x, ds):
    return [C[y + dy, x + dx] for dy, dx in ds]


def sep_line(C, I, y, x):
    """字と 字の さかいめの ふち（字の 中 → ふち 1〜3 ドット → 字の 中）か"""
    for dy, dx in N4:
        if not I[y - dy, x - dx]: continue
        for k in range(1, 4):
            v = C[y + dy * k, x + dx * k]
            if v != 'O':
                if v in 'FHS': return True
                break
    return False


def clean(C):
    y0, y1, x0, x1 = BOX
    for _ in range(2):                               # 1. ざらつきを とる（上下左右が みな 同じ ほかの しゅるいの 点だけ）
        E = C.copy()
        for y in range(y0, y1):
            for x in range(x0, x1):
                n = nb(C, y, x, N4)
                if C[y, x] not in n and len(set(n)) == 1: E[y, x] = n[0]
                elif C[y, x] not in n and C[y, x] in 'FHS' and all(v in 'FHS' for v in n): E[y, x] = 'F'
        C = E
    C[C == 'G'] = 'W'                                # 灰色は 白に（字の まわりの にじみ）
    R = np.isin(C, list(LETTER))                     # 2. 字の かけらと あな
    lab, n = ndimage.label(R, structure=np.ones((3, 3)))
    for i in range(1, n + 1):
        if (lab == i).sum() < 4: C[lab == i] = 'W'
    R = np.isin(C, list(LETTER))
    lab, n = ndimage.label(~R)
    for i in range(1, n + 1):
        h = lab == i
        if h.sum() <= 1 and not h[0].any(): C[h] = 'O'
    R = np.isin(C, list(LETTER))
    I = np.isin(C, list('FHS'))
    E = C.copy()
    for y in range(y0, y1):                          # 3. 字の ふちは 1 ドット
        for x in range(x0, x1):
            if not R[y, x]: continue
            out4 = not all(R[y + dy, x + dx] for dy, dx in N4)
            out8 = not all(R[y + dy, x + dx] for dy, dx in N8)
            if I[y, x] and out4:
                E[y, x] = 'O'                        # 字の 中が 白に じかに さわる 所は ふちに
            elif C[y, x] == 'O' and not out8:
                if not sep_line(C, I, y, x) and any(I[y + dy, x + dx] for dy, dx in N4):
                    E[y, x] = 'F'                    # 2 ドットの ふちの 内がわは 字の 中に（字と 字の さかいめは のこす）
    C = E
    for y in range(y0, y1):                          # 4. 字の 中の 光と かげ
        for x in range(x0, x1):
            if C[y, x] in 'FHS':
                C[y, x] = 'S' if C[y + 1, x] == 'O' and C[y - 1, x] != 'O' else \
                    'H' if C[y - 1, x] == 'O' or C[y, x - 1] == 'O' else 'F'
    S = C != '.'                                     # 5. 外の ふち
    S = ndimage.binary_fill_holes(S)
    ring = S & ~ndimage.binary_erosion(S, structure=np.ones((3, 3)))
    C[ring] = 'K'
    for y, x in zip(*np.nonzero(ring)):
        for dy, dx in N4:
            if S[y + dy, x + dx] and not ring[y + dy, x + dx] and C[y + dy, x + dx] == 'W':
                C[y + dy, x + dx] = 'B'
    return C


def q(c): return tuple(min(248, max(0, int(round(v)))) // 8 * 8 for v in c)


def colour(k, y):
    if k != 'F': return q(COL[k])
    a, b, c0, c1 = GRAD
    t = min(1, max(0, ((y - a) // 2 * 2) / (b - a)))
    return q(tuple(c0[i] + (c1[i] - c0[i]) * t for i in range(3)))


def main():
    os.makedirs(f'{JJP_SCR}/title_logo_gen', exist_ok=True)
    jy, JP, sky = grab(os.path.join(ROOT, 'roms', 'journey_v104.gba'), 750, f'{JJP_SCR}/title_logo_gen/jy.sav', clear=True)
    C = clean(classify(downscale(), sky))
    np.save(f'{JJP_SCR}/title_logo_gen/cls.npy', C)
    img = {}
    for y, x in zip(*np.nonzero(C != '.')):
        img[(y, x)] = colour(C[y, x], y)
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
    ys, xs = np.nonzero(C != '.')
    print('%s  %d 色  ロゴ x %d〜%d y %d〜%d' % (OUT, len(cols), xs.min(), xs.max(), ys.min(), ys.max()))


if __name__ == '__main__':
    main()
