"""ブログ用の 画面を とる 土台。testkit/final_d/f.py を 使う。
   ROM は BLOG_ROM（既定 /tmp/blog.gba）、ステートは /tmp/final_d/ss など（作業の ときの まま）、画面は BLOG_SHOTS（既定 /tmp/blogcap/shots）"""
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'testkit', 'final_d'))
sys.path.insert(0, os.path.join(HERE, '..', 'harness'))
import f as F
from gba import GBA
ROM = os.environ.get('BLOG_ROM', '/tmp/blog.gba')
SH = os.environ.get('BLOG_SHOTS', '/tmp/blogcap/shots')
os.makedirs(SH, exist_ok=True)
os.makedirs('/tmp/final_d/sav', exist_ok=True)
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
