# つかう フラグ・変数に ほかから 書きこみが ないか（マップを いくつか まわる・セーブ・道場・やせい）
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from k import *
m = M('home', ('jp',), 'watch')
g = m.G['jp']
sb1 = m.sb1('jp')
lo = sb1 + 0x1270 + 0x101 // 8; hi = sb1 + 0x1270 + 0x369 // 8 + 1
vlo = sb1 + 0x1390 + 2 * (0x40BD - 0x4000); vhi = sb1 + 0x1390 + 2 * (0x40D3 - 0x4000)
g.watch(lo, hi)
for gg, n, x, y in [(37, 1, 10, 10), (37, 2, 10, 10), (37, 3, 10, 10), (37, 5, 20, 20), (37, 6, 20, 20), (35, 72, 10, 10), (37, 0, 10, 8)]:
    m.warp(gg, n, x, y, wait=200)
    for k in 'U U L L D D R R'.split(): m.keys('H%s20' % k)
m.keys('S W60 A W60 A W100 A W200 B W40 B W40')
g.wlog(f'{JJP_SCR}/kitf/wflags.txt')
ls = open(f'{JJP_SCR}/kitf/wflags.txt').read().splitlines()
mine = set(range(0x101, 0x154)) | set(range(0x309, 0x343)) | set(range(0x35D, 0x369))
bad = []
for l in ls:
    a = int(l.split()[1], 16)
    byte = a - (sb1 + 0x1270)
    flags = set(range(8 * byte, 8 * byte + 8))
    if flags & mine: bad.append(l[:60])
print('flag writes', len(ls), 'touching mine (byte)', len(bad), bad[:10])
