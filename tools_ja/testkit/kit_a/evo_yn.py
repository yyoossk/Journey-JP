# 進化の画面で「わすれさせますか？」の はい／いいえ が 出るまで A を 押して ステート evoyn を つくる
#   python3 evo_yn.py [もとの ステート evo1] [つくる名前 evoyn]
#   evo1：ng5（新しい ゲームの はじめ）＋ setup.cat で キャタピー Lv6 に ふしぎなアメ → 進化の 画面（seq.py で作る）
import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k import *
TASKS = 0x3006F78   # gTasks
EVO = 0x814F945          # Task_EvolutionScene（日本語版も 英語 v1.0.4 も 同じ 場所）
src = sys.argv[1] if len(sys.argv) > 1 else 'evo1'
dst = sys.argv[2] if len(sys.argv) > 2 else 'evoyn'
want = int(os.environ.get('MV', '4'))      # MVSTATE_HANDLE_YES_NO
vers = tuple(os.environ.get('VERS', 'jp,base').split(','))
m = F.M(src, vers, 'evoyn')

def st(g):
    for i in range(16):
        d = g.read(TASKS + 40 * i, 40)
        fn, act = struct.unpack_from('<IB', d)
        if act and fn == EVO:
            return struct.unpack_from('<16h', d, 8)
    return None

for t, g in m.G.items():
    for n in range(200):
        s = st(g)
        if s and s[0] == 22 and s[6] == want:
            break
        g.press('a', 4, 26) if not s or s[0] != 22 or s[6] not in (3, 4) else g.run(10)
    print(t, n, st(g))
m.run(5)
m.save(dst)
pairs([m.shot('evoyn')], '/tmp/kita/%s.png' % dst)
m.close()
