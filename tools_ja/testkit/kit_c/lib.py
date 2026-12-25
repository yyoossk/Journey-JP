"""kit_c の確かめ用：tools_ja/testkit/final_d/f.py（testkit/final_d）を使う。ROM は KC_ROM（既定 work/journey_jp.gba）"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import os, sys, struct
sys.path.insert(0, f'{JJP_TK}/final_d')
import f as F
F.SH = f'{JJP_SCR}/kc/shots'
F.V['jp'] = dict(F.V['jp'], rom=os.environ.get('KC_ROM', JJP_ROM))
F.V['base'] = dict(F.V['jp'], rom=os.environ.get('KC_BASE', f'{JJP_SCR}/kitc_base.gba'))
F.SS_ALIAS = {}
from PIL import Image


class M(F.M):
    def load(self, st):
        ss = F.SS
        if st.startswith('ff:'):                  # testkit/final_f の ステート（work/scratch/final_f/ss）
            ss, st = f'{JJP_SCR}/final_f/ss', st[3:]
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
