"""ブログ用の 画面を とる 土台。testkit/final_d/f.py を 使う。
   ROM は BLOG_ROM（既定 work/journey_jp.gba）、ステートは work/scratch/final_d/ss など（作業の ときの まま）、画面は BLOG_SHOTS（既定 work/scratch/blogcap/shots）"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'testkit', 'final_d'))
sys.path.insert(0, os.path.join(HERE, '..', 'harness'))
import f as F
from gba import GBA
ROM = os.environ.get('BLOG_ROM', JJP_ROM)
SH = os.environ.get('BLOG_SHOTS', f'{JJP_SCR}/blogcap/shots')
os.makedirs(SH, exist_ok=True)
os.makedirs(f'{JJP_SCR}/final_d/sav', exist_ok=True)
F.V['jp'] = dict(F.V['jp'], rom=ROM)
F.SH = SH


class M(F.M):
    def __init__(self, state, tag='x'):
        super().__init__(None, ('jp',), tag)
        self.g = self.G['jp']
        if state:
            self.load(state)
    def load(self, st):
        p = st if st.endswith('.ss') else '%s/%s_jp.ss' % (F.SS, st)
        self.g.load_state(p); self.g.run(1)
    def snap(self, name):
        p = '%s/%s.png' % (SH, name); self.g.shot(p); return p
    def wild(self, species, level, sp2=0, lv2=0):
        self.script(b'\xb6' + struct.pack('<HBHHBH', species, level, 0, sp2, lv2, 0) + b'\xb7', press=True)
