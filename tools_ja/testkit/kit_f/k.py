# kit_f の確かめの道具の土台：/tmp/final_d/lib/f.py（tools_ja/testkit/final_d と同じ）を使う
#   'jp' = 機能を入れた ROM（KITF_ROM、既定 /tmp/kitf.gba）。ステートは /tmp/kitf/ss → /tmp/final_d/ss → /tmp/play104_c/ss
import sys, os, struct
sys.path.insert(0, '/tmp/final_d/lib')
import f as F
F.V['jp'] = dict(F.V['jp'], rom=os.environ.get('KITF_ROM', '/tmp/kitf.gba'))
F.V['base'] = dict(F.V['jp'], rom=os.environ.get('KITF_BASE', '/tmp/kitf/base.gba'))
F.SH = '/tmp/kitf/shots'
SS = '/tmp/kitf/ss'
def _load2(self, st):
    for t, g in self.G.items():
        for p in ('%s/%s_%s.ss' % (SS, st, t), '%s/%s_jp.ss' % (SS, st), '%s/%s_jp.ss' % (F.SS, st),
                  '/tmp/play104_c/ss/%s.jp.ss' % st):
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
