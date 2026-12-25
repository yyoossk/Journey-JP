# kit_f の確かめの道具の土台：tools_ja/testkit/final_d/f.py（tools_ja/testkit/final_d と同じ）を使う
#   'jp' = 機能を入れた ROM（KITF_ROM、既定 work/journey_jp.gba）。ステートは work/scratch/kitf/ss → work/scratch/final_d/ss → work/scratch/play104_c/ss
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os, struct
sys.path.insert(0, f'{JJP_TK}/final_d')
import f as F
F.V['jp'] = dict(F.V['jp'], rom=os.environ.get('KITF_ROM', JJP_ROM))
F.V['base'] = dict(F.V['jp'], rom=os.environ.get('KITF_BASE', f'{JJP_SCR}/kitf/base.gba'))
F.SH = f'{JJP_SCR}/kitf/shots'
SS = f'{JJP_SCR}/kitf/ss'
def _load2(self, st):
    for t, g in self.G.items():
        for p in ('%s/%s_%s.ss' % (SS, st, t), '%s/%s_jp.ss' % (SS, st), '%s/%s_jp.ss' % (F.SS, st),
                  f'{JJP_SCR}/play104_c/ss/%s.jp.ss' % st):
            if os.path.exists(p): break
        g.load_state(p); g.run(1)
def _save2(self, st):
    for t, g in self.G.items(): g.save_state('%s/%s_%s.ss' % (SS, st, t))
F.M.load = _load2
F.M.save = _save2
M = F.M
DOJO = 0x0203C058
MODE = DOJO + 0x1AA
def _getvar(self, t, v): return self.G[t].r16(self.sb1(t) + 0x1390 + 2 * (v - 0x4000))
def _setvar(self, v, val):
    for t, g in self.G.items(): g.w16(self.sb1(t) + 0x1390 + 2 * (v - 0x4000), val)
F.M.getvar = _getvar
F.M.setvar = _setvar
def setteam_lv(m, lv, team=None):
    team = team or F.TEAM
    for t, g in m.G.items():
        for slot, (sp, mv, it) in enumerate(team):
            b = F.mkmon(m, t, slot, sp, mv, it, lvl=lv)
            for i in range(0, 100, 4): g.w32(F.V[t]['party'] + 100 * slot + i, struct.unpack_from('<I', b, i)[0])
        g.w8(F.V[t]['count'], len(team))
