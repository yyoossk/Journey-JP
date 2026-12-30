# ポケモンの 絵・色の 直しの 確かめ：てもちの 1 ばんめを ムゲンダイナ（1229）・ナマコブシ（771）に して、
# ステータスの 画面（おもての 絵）を old（v1.0.2）・jp・e4 で ならべて 写す → work/scratch/learnset/gfx_<種族>.png
#   python3 gfx_sum.py [種族 …]
import sys
from PIL import Image
from lib import *
KM = {'A': 'a', 'B': 'b', 'U': 'up', 'D': 'down', 'S': 'start'}


def keys(g, s):
    for t in s.split():
        if t.startswith('W'): g.run(int(t[1:])); continue
        g.press(KM[t], 6, 20); g.run(30)


def main():
    sps = [int(x) for x in sys.argv[1:]] or [1229, 771]
    for sp in sps:
        ims = []
        for t in ('old', 'jp', 'e4'):
            x = T(t)
            x.setmon(sp, 50)
            x.g.call(x.v['initmoves'], x.v['party'])
            keys(x.g, 'S W40 D W20 A W90 A W30 A W120')
            f = '%s/learnset/gfx_%d_%s.png' % (JJP_SCR, sp, t)
            x.g.shot(f); ims.append(Image.open(f).convert('RGB')); x.close()
        out = Image.new('RGB', (sum(i.width for i in ims) + 8 * (len(ims) - 1), ims[0].height), (60, 60, 60))
        xo = 0
        for i in ims:
            out.paste(i, (xo, 0)); xo += i.width + 8
        out.save('%s/learnset/gfx_%d.png' % (JJP_SCR, sp))
        print('%s/learnset/gfx_%d.png' % (JJP_SCR, sp))


if __name__ == '__main__':
    main()
