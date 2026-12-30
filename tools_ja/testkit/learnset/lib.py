# わざの おぼえかた（レベルの わざの表）の 確かめ用の 小物
#   jp・e4・e5 の ROM で 同じ ステートを ひらき、てもちの ポケモンを 書きかえて ゲームの 関数を 呼ぶ
import os as _jo
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_SCR = _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'
import sys, struct, os
sys.path.insert(0, JJP_ROOT + '/tools_ja/harness')
from gba import GBA

PERM = ['GAEM', 'GAME', 'GEAM', 'GEMA', 'GMAE', 'GMEA', 'AGEM', 'AGME', 'AEGM', 'AEMG', 'AMGE', 'AMEG',
        'EGAM', 'EGMA', 'EAGM', 'EAMG', 'EMGA', 'EMAG', 'MGAE', 'MGEA', 'MAGE', 'MAEG', 'MEGA', 'MEAG']
V = {
    'jp': dict(rom=JJP_ROM, party=0x2036130, si=0x9C5278, rule=0x81934BD),
    'e4': dict(rom=JJP_ROOT + '/roms/journey_v104.gba', party=0x2036130, si=0x9C5278, rule=0x81934BD),
    'e5': dict(rom=JJP_ROOT + '/roms/journey_v105.gba', party=0x2005568, si=0xACE38C, rule=None,
               initmoves=0x8211005),
}
V['old'] = dict(V['jp'], rom=os.environ.get('OLD_ROM') or JJP_SCR + '/jp_v102.gba')   # 直す 前の 日本語版（くらべる 用）
V['jp']['initmoves'] = V['e4']['initmoves'] = V['old']['initmoves'] = 0x81EE389   # GiveBoxMonInitialMoveset（v1.0.4）
STATE = JJP_SCR + '/final_d/ss/home_%s.ss'


# v1.0.5（expansion の 新しい 形）は ならびが きまっていて（G A M E）、はじめの 9 語だけ 暗号、
# チェックサムは 語の 上下を 足す（final_d/f.py の mkmon と おなじ）
def nenc(t):
    return 9 if t == 'e5' else 12


def dec(m, t='jp'):
    pid, otid = struct.unpack_from('<II', m, 0)
    key = pid ^ otid
    raw = bytearray(48)
    for k in range(12):
        struct.pack_into('<I', raw, 4 * k, struct.unpack_from('<I', m, 0x20 + 4 * k)[0] ^ (key if k < nenc(t) else 0))
    o = 'GAME' if t == 'e5' else PERM[pid % 24]
    return raw, o


def enc(m, raw, t='jp'):
    m = bytearray(m)
    pid, otid = struct.unpack_from('<II', m, 0)
    key = pid ^ otid
    if t == 'e5':
        ck = 0
        for i in range(12):
            v = struct.unpack_from('<I', raw, 4 * i)[0]; ck += v + (v >> 16)
        ck &= 0xFFFF
    else:
        ck = sum(struct.unpack_from('<24H', raw)) & 0xFFFF
    struct.pack_into('<H', m, 0x1C, ck)
    for k in range(12):
        struct.pack_into('<I', m, 0x20 + 4 * k, struct.unpack_from('<I', raw, 4 * k)[0] ^ (key if k < nenc(t) else 0))
    return bytes(m)


def sub(raw, o, c):
    i = o.index(c)
    return 12 * i


def exp_for(rate, n):
    # 0 MEDIUM_FAST, 1 ERRATIC, 2 FLUCTUATING, 3 MEDIUM_SLOW, 4 FAST, 5 SLOW
    if n <= 1:
        return 0
    if rate == 0: return n ** 3
    if rate == 3: return max(0, 6 * n ** 3 // 5 - 15 * n * n + 100 * n - 140)
    if rate == 4: return 4 * n ** 3 // 5
    if rate == 5: return 5 * n ** 3 // 4
    if rate == 1:
        if n <= 50: return n ** 3 * (100 - n) // 50
        if n <= 68: return n ** 3 * (150 - n) // 100
        if n <= 98: return n ** 3 * ((1911 - 10 * n) // 3) // 500
        return n ** 3 * (160 - n) // 100
    if rate == 2:
        if n <= 15: return n ** 3 * ((n + 1) // 3 + 24) // 50
        if n <= 36: return n ** 3 * (n + 14) // 50
        return n ** 3 * (n // 2 + 32) // 50
    raise ValueError(rate)


class T:
    def __init__(self, t, state=None):
        self.t = t; self.v = V[t]
        self.rom = open(self.v['rom'], 'rb').read()
        self.g = GBA(self.v['rom'])
        self.g.load_state(state or STATE % ('jp' if t == 'old' else t))
        self.g.run(2)
        self.g.cmd('climit', 20000000)
        self.orig = self.g.read(self.v['party'], 100)

    def growth(self, sp):
        # gSpeciesInfo +0x15 growthRate（expansion 1.17）
        return self.rom[self.v['si'] + 0x108 * sp + 0x15]

    def setmon(self, sp, lv, slot=0):
        raw, o = dec(self.orig, self.t)
        g = sub(raw, o, 'G')
        s = struct.unpack_from('<H', raw, g)[0]
        struct.pack_into('<H', raw, g, (s & ~0x7FF) | sp)
        e = struct.unpack_from('<I', raw, g + 4)[0]
        struct.pack_into('<I', raw, g + 4, (e & ~0x1FFFFF) | exp_for(self.growth(sp), lv))
        a = sub(raw, o, 'A')
        for k in range(4):
            struct.pack_into('<H', raw, a + 2 * k, 0)
        m = bytearray(enc(self.orig, raw, self.t))
        m[0x54] = lv
        addr = self.v['party'] + 100 * slot
        tmp = '%s/learnset/_m_%s_%d.bin' % (JJP_SCR, self.t, os.getpid())
        os.makedirs(os.path.dirname(tmp), exist_ok=True)
        open(tmp, 'wb').write(bytes(m))
        self.g.cmd('poke', '%X' % addr, tmp)
        return addr

    def setmon_keep(self, sp, lv, slot=0):
        """いまの わざの まま レベル（けいけんち・+0x54）だけ かえる"""
        addr = self.v['party'] + 100 * slot
        m = self.g.read(addr, 100)
        raw, o = dec(m, self.t)
        g = sub(raw, o, 'G')
        e = struct.unpack_from('<I', raw, g + 4)[0]
        struct.pack_into('<I', raw, g + 4, (e & ~0x1FFFFF) | exp_for(self.growth(sp), lv))
        m = bytearray(enc(m, raw, self.t))
        m[0x54] = lv
        tmp = '%s/learnset/_m_%s_%d.bin' % (JJP_SCR, self.t, os.getpid())
        open(tmp, 'wb').write(bytes(m))
        self.g.cmd('poke', '%X' % addr, tmp)
        return addr

    def moves(self, slot=0):
        if self.t == 'e5':      # v1.0.5 の わざの 入れ方は ちがうので ゲームの GetBoxMonData（MON_DATA_MOVE1＝0x14）で 読む
            a = self.v['party'] + 100 * slot
            return [int(self.g.call(0x82108DD, a, 0x14 + i, 0).split()[0], 16) for i in range(4)]
        m = self.g.read(self.v['party'] + 100 * slot, 100)
        raw, o = dec(m, self.t)
        a = sub(raw, o, 'A')
        return [x & 0x7FF for x in struct.unpack_from('<4H', raw, a)]

    def initial(self, sp, lv):
        addr = self.setmon(sp, lv)
        self.g.call(self.v['initmoves'], addr, 0)
        return self.moves()

    def rule(self):
        if not self.v['rule']:
            return None
        return int(self.g.call(self.v['rule']).split()[0], 16)

    def close(self):
        self.g.close()
