# 1 つのステートで：ROM を読みこみ、あきの区間を読んだら記録しながら、メニュー・会話・歩きを動かす。画面を数枚とる
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os, hashlib
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
rom, free, st, tag = sys.argv[1:5]
g = GBA(rom)
g.load_state(st); g.hold('none')
if free != '-': g.rwatch(free)
name = os.path.basename(st).split('.')[0]
hs = []
def snap():
    f = f'{JJP_SCR}/sp/rt/%s_%s_%d.png' % (name, tag, len(hs)); g.shot(f)
    hs.append(hashlib.md5(open(f,'rb').read()).hexdigest()[:8])
def P(k, n=1, w=20):
    for _ in range(n):
        g.press(k, 6, 10); g.run(w)
g.run(60)
P('A', 6, 40); snap()
P('B', 3, 20)
for i in range(9):
    P('START', 1, 30)
    P('DOWN', i, 8)
    P('A', 1, 90); snap()
    P('A', 2, 40)
    P('RIGHT', 2, 30); snap()
    P('DOWN', 2, 20)
    P('B', 4, 30)
for k in ('UP', 'LEFT', 'DOWN', 'RIGHT'):
    g.hold(k); g.run(70); g.hold('none'); P('A', 3, 30); snap(); P('B', 2, 20)
g.run(60); snap()
n = 0; lines = []
if free != '-':
    tmp = f'{JJP_SCR}/sp/rt/_%d.log' % os.getpid()
    n = g.rlog(tmp); lines = sorted(set(open(tmp).read().splitlines()))[:30]
g.close()
print(name, tag, n, ' '.join(hs))
for l in lines: print('   ', l)
