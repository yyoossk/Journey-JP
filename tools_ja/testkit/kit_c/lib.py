"""kit_c の確かめ用：/tmp/final_d/lib/f.py（testkit/final_d）を使う。ROM は KC_ROM（既定 /tmp/kitc.gba）"""
import os, sys, struct
sys.path.insert(0, '/tmp/final_d/lib')
import f as F
F.SH = '/tmp/kc/shots'
F.V['jp'] = dict(F.V['jp'], rom=os.environ.get('KC_ROM', '/tmp/kitc.gba'))
F.V['base'] = dict(F.V['jp'], rom=os.environ.get('KC_BASE', '/tmp/kitc_base.gba'))
F.SS_ALIAS = {}
from PIL import Image


class M(F.M):
    def load(self, st):
        ss = F.SS
        if st.startswith('ff:'):                  # testkit/final_f の ステート（/tmp/final_f/ss）
            ss, st = '/tmp/final_f/ss', st[3:]
        for t, g in self.G.items():
            tt = 'jp' if t == 'base' else t
            p = '%s/%s_%s.ss' % (ss, st, t)
            if not os.path.exists(p): p = '%s/%s_%s.ss' % (ss, st, tt)
            g.load_state(p); g.run(1)


def sheet(fs, out, cols=4):
    ims = [Image.open(x).convert('RGB') for x in fs]
    w, h = ims[0].size; r = (len(ims) + cols - 1) // cols
    S = Image.new('RGB', (w * cols, h * r))
    for i, im in enumerate(ims): S.paste(im, ((i % cols) * w, (i // cols) * h))
    S.save(out)
