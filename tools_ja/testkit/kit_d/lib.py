"""kit_d の確かめ用：/tmp/final_d/lib/f.py（testkit/final_d）を使う。ROM は KD_ROM（既定 /tmp/kitd.gba）、くらべる ROM は KD_BASE"""
import os, sys, struct
sys.path.insert(0, '/tmp/final_d/lib')
import f as F
F.SH = '/tmp/kd/shots'
os.makedirs(F.SH, exist_ok=True)
F.V['jp'] = dict(F.V['jp'], rom=os.environ.get('KD_ROM', '/tmp/kitd.gba'))
F.V['base'] = dict(F.V['jp'], rom=os.environ.get('KD_BASE', '/tmp/kitd_base.gba'))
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
