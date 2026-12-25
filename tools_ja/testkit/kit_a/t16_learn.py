# #16 わざを 覚えるときの「わすれさせますか？」の カーソルが「いいえ」から か、A の 連打で わすれないか を
# jp（入れた ROM）と base（入れる前）で くらべる。どれも 新しい ゲーム（ng5）から（mk_learn.sh の ステート）
#   evo：進化（evoyn から）、bat：たたかいの レベルアップ（bat0 から）、bag：バッグの ふしぎなアメ（pyn0 から）、
#   tm：バッグの わざマシン（ng5 から）、rl：ステータスの START で おもいだす（ng5 から）
#   はい／いいえ が 出た ところで カーソルを 読み（たたかい・進化は gBattleCommunication[1]、ほかは sMenu.cursorPos）、
#   そのあと A を 8 回 押して てもちの わざを 見る。画面は work/scratch/kita/t16_<名前>.png
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k import *
import setup
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'daycare'))
import mon as MON
BC1 = 0x02002955          # gBattleCommunication[1]
MENU_CUR = 0x02035536     # sMenu.cursorPos
PARTY = 0x02036130

def moves(g, slot):
    d = MON.dec(g.read(PARTY + 100 * slot, 80))
    return list(struct.unpack_from('<4H', d['sub']['A'], 0))

CASES = {
    #  名前: (ステート, 用意, はい／いいえ まで の キー, カーソルの 場所, ポケモン)
    'evo': ('evoyn', '', 'W20', BC1, 0),
    'bat': ('bat0', '', 'A W60 A W60 A W60 A W60 A W60 A W60', BC1, 0),
    'bag': ('pyn0', '', 'A W60 A W60', MENU_CUR, 1),
    'tm': ('ng5', 'rat_tm', 'S W40 D W20 D W20 A W90 L W30 L W30 D W20 D W20 D W20 D W20 D W20 A W40 A W60 A W60 A W60 A W60', MENU_CUR, 0),
    'rl': ('ng5', 'rat8', 'S W40 D W20 A W90 A W30 A W90 R W40 R W40 S W60 A W60 A W60 A W60 A W60', MENU_CUR, 0),
}
def main():
    ok = True
    names = sys.argv[1:] or list(CASES)
    for nm in names:
        st, su, ks, cur, slot = CASES[nm]
        m = F.M(st, ('jp', 'base'), 't16' + nm)
        m.run(20)
        if su: getattr(setup, su)(m)
        rows = m.keys(ks + ' .')
        c = {t: m.G[t].r8(cur) for t in m.G}
        before = {t: moves(g, slot) for t, g in m.G.items()}
        for i in range(8):
            rows += m.keys('A W60 .')
        after = {t: moves(g, slot) for t, g in m.G.items()}
        for t in m.G:
            print('%-4s %-4s カーソル=%d（%s）  わざ %s → %s %s' % (nm, t, c[t], 'いいえ' if c[t] else 'はい', before[t], after[t],
                  'かわらない' if before[t] == after[t] else 'わすれた'))
        ok &= c['jp'] == 1 and before['jp'] == after['jp']
        pairs(rows, f'{JJP_SCR}/kita/t16_%s.png' % nm)
        m.close()
    print('OK' if ok else 'NG')


if __name__ == '__main__':
    main()
