# seq.py の 用意（SETUP=…）
import struct
from k import F

def abra(m):
    """ケーシィ Lv15（はたく・からてチョップ・おうふくビンタ・いあいぎり）を 1 ぴきめに、ふしぎなアメ 5 こ"""
    team = [(63, [1, 2, 3, 15], 0)]
    for t, g in m.G.items():
        b = F.mkmon(m, t, 0, 63, [1, 2, 3, 15], 0, lvl=15)
        b = bytearray(b)
        for i in range(0, 100, 4): g.w32(F.V[t]['party'] + i, struct.unpack_from('<I', b, i)[0])
        g.w8(F.V[t]['count'], 1)
    m.additem(102, 5)

def team(m, mons):
    for t, g in m.G.items():
        for s, (sp, mv, lv) in enumerate(mons):
            b = F.mkmon(m, t, s, sp, mv, 0, lvl=lv)
            if lv < 100:   # けいけんちを その レベルの ちょうど（中くらいに おそい・はやい の どちらでも こえない 小さめ）に
                b = bytearray(b)
            for i in range(0, 100, 4): g.w32(F.V[t]['party'] + 100 * s + i, struct.unpack_from('<I', b, i)[0])
        g.w8(F.V[t]['count'], len(mons))

def cat(m):
    """キャタピー Lv6（たいあたり・いとをはく・むしくい・はたく）、コラッタ Lv6（たいあたり・しっぽをふる・でんこうせっか・はたく）、ふしぎなアメ 5 こ"""
    team(m, [(10, [33, 81, 450, 1], 6), (19, [33, 39, 98, 1], 6)])
    m.additem(102, 5)

import sys as _s, os as _o
_s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), '..', 'daycare'))
import mon as _mon

def set_exp(m, slot, exp):
    for t, g in m.G.items():
        a = F.V[t]['party'] + 100 * slot
        b = _mon.enc_set_exp(g.read(a, 80), exp)
        for i in range(0, 80, 4): g.w32(a + i, struct.unpack_from('<I', b, i)[0])

def rat_battle(m):
    """コラッタ Lv6（けいけんち 340：あと 3 で Lv7、きあいだめを おぼえる）を 1 ぴきめにして、やせいの ポッポ Lv2 と たたかう"""
    team(m, [(19, [33, 39, 98, 1], 6)])
    set_exp(m, 0, 340)
    # setwildbattle ポッポ Lv2 ; dowildbattle
    m.script(bytes([0xB6]) + struct.pack('<HBHHBH', 16, 2, 0, 0, 0, 0) + bytes([0xB7]))

def rat8(m):
    """コラッタ Lv8（たいあたり・しっぽをふる・でんこうせっか・はたく。きあいだめ（Lv7）を おもいだせる）だけ"""
    team(m, [(19, [33, 39, 98, 1], 8)])

def rat_tm(m):
    """コラッタ Lv8（わざ 4 つ）と わざマシン 01〜08"""
    team(m, [(19, [33, 39, 98, 1], 8)])
    for i in range(8):
        m.additem(582 + i, 1)

def forget(m):
    """キャタピー Lv6（わざ 4 つ）、コラッタ Lv6（わざ 4 つ）、ポッポ Lv5（たいあたり だけ）、タマゴ（ピチュー）"""
    team(m, [(10, [33, 81, 450, 1], 6), (19, [33, 39, 98, 1], 6), (16, [33, 0, 0, 0], 5), (172, [84, 0, 0, 0], 5)])
    # 4 ひきめを タマゴに（MON_DATA_IS_EGG：ずかん番号・タマゴの ビットは もようの ところ（M）の いちばん上の ビット）
    for t, g in m.G.items():
        a = F.V[t]['party'] + 300
        b = bytearray(g.read(a, 100))
        d = _mon.dec(b); raw = d['raw']; i = d['order'].index('M')
        v = struct.unpack_from('<I', raw, 12 * i + 4)[0] | 0x40000000
        struct.pack_into('<I', raw, 12 * i + 4, v)
        ck = sum(struct.unpack_from('<24H', raw)) & 0xFFFF
        struct.pack_into('<H', b, 0x1C, ck)
        key = d['pid'] ^ struct.unpack_from('<I', b, 4)[0]
        for k in range(12): struct.pack_into('<I', b, 0x20 + 4 * k, struct.unpack_from('<I', raw, 4 * k)[0] ^ key)
        b[0x13] |= 0x04      # flags：タマゴ（名前）
        for k in range(0, 100, 4): g.w32(a + k, struct.unpack_from('<I', b, k)[0])
