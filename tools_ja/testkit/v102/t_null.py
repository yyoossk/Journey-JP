"""たたかいを さいごまで：通信の 入れ物（NULL）への 書きこみが ないか・おわったあと ヒープが もとに もどるか
  python3 t_null.py [ステート …]（jp）"""
from common import *
for st in sys.argv[1:] or ['act', 'wcave', 'wcave2', 'wout']:
    M = f.M(st, ('jp',), tag='null' + st); g = M.G['jp']
    print(st, '通信の 入れ物', hex(g.r32(0x02002BD4)), hex(g.r32(0x02002BD0)))
    g.watch(0x0, 0x4000)
    f.battle_loop(M, 'jp', 'null' + st, maxp=150, every=1000)
    lf = f'{DIR}/_null_{os.getpid()}.txt'; g.wlog(lf)
    n = sum(1 for l in open(lf) if l.strip()); os.remove(lf)
    _, fr, big = heap(g, f.V['jp']['rom'], HEAP_SIZE['jp'])
    print(st, 'フィールドに もどった' if M.in_ow('jp') else 'もどらない', '0〜0x4000 への 書きこみ', n, 'ヒープの あき %X' % fr,
          'OK' if n == 0 and M.in_ow('jp') else 'NG')
    M.close()
