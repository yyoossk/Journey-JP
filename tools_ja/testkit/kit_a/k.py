# kit_a の確かめの道具の土台：tools_ja/testkit/final_d/f.py（tools_ja/testkit/final_d/lib/f.py と同じ）を使う
#   'jp' = 機能を入れた ROM（KITA_ROM、既定 work/journey_jp.gba）、'base' = 入れる前（KITA_BASE、既定 work/scratch/kita_base.gba）
#   ステートは work/scratch/final_d/ss の <名前>_jp.ss を どちらにも 読む（RAM の作りは同じ）
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os
sys.path.insert(0, f'{JJP_TK}/final_d')
import f as F
from PIL import Image
F.V['base'] = dict(F.V['jp'], rom=os.environ.get('KITA_BASE', f'{JJP_SCR}/kita_base.gba'))
F.V['jp'] = dict(F.V['jp'], rom=os.environ.get('KITA_ROM', JJP_ROM))
F.SH = f'{JJP_SCR}/kita/shots'
os.makedirs(F.SH, exist_ok=True)
_load = F.M.load
SS = f'{JJP_SCR}/kita/ss'          # kit_a で 作った ステート（なければ work/scratch/final_d/ss）
os.makedirs(SS, exist_ok=True)
def _load2(self, st):
    for t, g in self.G.items():
        for p in ('%s/%s_%s.ss' % (SS, st, t), '%s/%s_%s.ss' % (F.SS, st, t), '%s/%s_jp.ss' % (SS, st), '%s/%s_jp.ss' % (F.SS, st)):
            if os.path.exists(p): break
        g.load_state(p); g.run(1)
def _save2(self, st):
    for t, g in self.G.items(): g.save_state('%s/%s_%s.ss' % (SS, st, t))
F.M.load = _load2
F.M.save = _save2
def sheet(fs, out, cols=4):
    ims = [Image.open(x).convert('RGB') for x in fs]
    w, h = ims[0].size; r = (len(ims) + cols - 1) // cols
    M = Image.new('RGB', (w * cols, h * r))
    for i, im in enumerate(ims): M.paste(im, ((i % cols) * w, (i // cols) * h))
    M.save(out)
def pairs(rows, out):
    """rows: M.shot() の 戻り（[jp, base]）の 並び → 左 jp・右 base の 表"""
    sheet([x for r in rows for x in r], out, len(rows[0]))
