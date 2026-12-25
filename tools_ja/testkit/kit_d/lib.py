"""kit_d の確かめ用：tools_ja/testkit/final_d/f.py（testkit/final_d）を使う。ROM は KD_ROM（既定 work/journey_jp.gba）、くらべる ROM は KD_BASE"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import os, sys, struct
sys.path.insert(0, f'{JJP_TK}/final_d')
import f as F
F.SH = f'{JJP_SCR}/kd/shots'
os.makedirs(F.SH, exist_ok=True)
F.V['jp'] = dict(F.V['jp'], rom=os.environ.get('KD_ROM', JJP_ROM))
F.V['base'] = dict(F.V['jp'], rom=os.environ.get('KD_BASE', f'{JJP_SCR}/kitd_base.gba'))
from PIL import Image


class M(F.M):
    def load(self, st):
        for t, g in self.G.items():
            p = st if st.endswith('.ss') else '%s/%s_jp.ss' % (F.SS, st)
            g.load_state(p); g.run(1)
    def wild(self, species, level, sp2=0, lv2=0):
        # setwildbattle species level item species2 level2 item2 ; dowildbattle（species2 が あれば ダブル）
        self.script(b'\xb6' + struct.pack('<HBHHBH', species, level, 0, sp2, lv2, 0) + b'\xb7', press=True)


def sheet(fs, out, cols=4):
    ims = [Image.open(x).convert('RGB') for x in fs]
    w, h = ims[0].size; r = (len(ims) + cols - 1) // cols
    S = Image.new('RGB', (w * cols, h * r))
    for i, im in enumerate(ims): S.paste(im, ((i % cols) * w, (i // cols) * h))
    S.save(out)
