"""v1.0.2 の 確かめ（たたかいの なかの ヒープ・BOX18）の 道具の 共通部分"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os, struct, shutil
sys.path.insert(0, f'{JJP_TK}/final_d')
import f                                   # final_d の M（ワープ・スクリプト・wild・battle_loop）
from gba import GBA

DIR = f'{JJP_SCR}/v102'
SS = f'{DIR}/ss'
SH = f'{DIR}/shots'
os.makedirs(SS, exist_ok=True); os.makedirs(SH, exist_ok=True)
f.SS = SS
f.SH = SH
# old：くらべる 前の 版の 日本語版（V102_OLD に ROM。v1.0.1 なら CRC 71B5DA50）。RAM の 番地は jp と 同じ
f.V['old'] = dict(f.V['jp']); f.V['old']['rom'] = os.environ.get('V102_OLD', '')
HEAP_PTR = 0x03001EB4          # sHeapStart（Alloc_ 0x81AA50C の 定数）
HEAP_SIZE = {'jp': 0x1C100 - 0xF00, 'old': 0x1C100 - 0xF00, 'e4': 0x1C100}
CB2_ASSERT = 0x08219289        # 「OUT OF MEMORY」などの 画面
BOX18 = 0x0203EF80             # 21 箱の phys 18（ボックス19）の 詰めた 30 ぴき（64 バイトずつ）
FOE_BUF_OLD = 0x0203F600       # v1.0.1 までの kit_d の あいての HP の 数字の 入れ物


def seed_states():
    """final_d の ステートを v102/ss に 写す（e4 の 洞窟は jp の ものを 使う。RAM の 形が 同じ）"""
    src = f'{JJP_SCR}/final_d/ss'
    for name, frm in (('map_d81_jp', 'map_d81_jp'), ('map_d81_old', 'map_d81_jp'), ('map_d81_e4', 'map_d81_jp'),
                      ('home_jp', 'home_jp'), ('home_old', 'home_jp'), ('home_e4', 'home_e4')):
        d = f'{SS}/{name}.ss'
        if not os.path.exists(d):
            shutil.copy(f'{src}/{frm}.ss', d)


_ROMD = {}
def _rs(rom, a):
    d = _ROMD.setdefault(rom, open(rom, 'rb').read())
    o = a - 0x8000000
    return d[o:o + 60].split(b'\0')[0].decode('latin1') if 0 <= o < len(d) else '?%X' % a


def heap(g, rom, size):
    """ヒープの ブロック：[(場所, 使っている, 大きさ, Alloc の 場所の 文)]、あき の 合計、いちばん 大きい あき"""
    st = g.r32(HEAP_PTR); data = g.read(st, size)
    p, out, free, big = st, [], 0, 0
    for _ in range(3000):
        o = p - st
        if not 0 <= o < size - 16:
            out.append((p, -1, 0, 'こわれている')); break
        fl, mg, szl, prv, nxt = struct.unpack_from('<HHIII', data, o)
        n, loc = szl & 0x3FFFF, ((fl >> 5) << 14) | (szl >> 18)
        out.append((p, fl & 1, n, _rs(rom, 0x8000000 | loc) if fl & 1 and loc else ''))
        if fl & 1 == 0:
            free += n; big = max(big, n)
        if nxt == st:
            break
        p = nxt
    return out, free, big
