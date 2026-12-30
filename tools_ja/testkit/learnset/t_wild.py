# じっさいの やせいの たたかい（setwildbattle ＋ dowildbattle）で 出てくる ポケモンの わざを、
# old（v1.0.2）・jp・英語 v1.0.5（e5）で くらべる（ステート home：マサラタウン。やせいの レベルが てもちに
# あわせられるので、てもちを その レベルの コラッタ 1 ぴきに する）。
#   ニドラン♀（29）・ニドラン♂（32）・コリンク（403）を いろいろな レベルで。画面は work/scratch/learnset/wild.png
#   python3 t_wild.py
import struct, sys
from PIL import Image
from fd import F, need, JJP_SCR
import lib
ST = 'ng5'          # 新しい ゲームの はじめ（マサラタウン。てもちが Lv の ひくい ころ）
CASES = [(29, 3), (29, 5), (29, 9), (32, 5), (32, 9), (403, 3), (403, 4), (403, 6), (403, 9)]


def enemy(m, t):
    """たたかいの あいての 1 ぴきめ（gEnemyParty ＝ gPlayerParty ＋ 600）の (種族, レベル, わざ)"""
    g = m.G[t]
    a = F.V[t]['party'] + 600
    mm = g.read(a, 100)
    raw, o = lib.dec(mm, t)
    sp = struct.unpack_from('<H', raw, lib.sub(raw, o, 'G'))[0] & 0x7FF
    if t == 'e5':
        mv = [int(g.call(0x82108DD, a, 0x14 + i, 0).split()[0], 16) for i in range(4)]
    else:
        mv = list(struct.unpack_from('<4H', raw, lib.sub(raw, o, 'A')))
    return sp, mm[0x54], mv


def main():
    need(ST)
    rows = []; ok = True
    for sp, lv in CASES:
        m = F.M(ST, ('old', 'jp', 'e5'), 'wild')
        F.setteam(m, [(19, [33, 39, 98, 1], 0)])         # てもちを 1 ぴきに（レベルは この あとで）
        for t, g in m.G.items():
            b = F.mkmon(m, t, 0, 19, [33, 39, 98, 1], 0, lvl=max(2, lv))
            for i in range(0, 100, 4): g.w32(F.V[t]['party'] + i, struct.unpack_from('<I', b, i)[0])
        m.script(bytes([0xB6]) + struct.pack('<HBHHBH', sp, lv, 0, 0, 0, 0) + bytes([0xB7]))
        m.run(700)
        res = {t: enemy(m, t) for t in m.G}
        rows.append(m.shot('wild%d_%d' % (sp, lv)))
        print('%4d Lv%-3d' % (sp, lv), '  '.join('%s Lv%d %s' % (t, res[t][1], res[t][2]) for t in m.G))
        ok &= res['jp'][0] == sp and res['jp'] == res['e5']
        m.close()
    F.sheet(rows, JJP_SCR + '/learnset/wild.png', 1)
    print('OK' if ok else 'NG', JJP_SCR + '/learnset/wild.png')


if __name__ == '__main__':
    main()
