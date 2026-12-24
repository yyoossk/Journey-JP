"""v1.0.5 の機能を v1.0.4 の日本語版に足す（v105_data：データ・スクリプトだけで足せるもの）

  build.py から  v105_data.patch(r, enc, alloc_raw, tw)  で呼ぶ（ptr_audit_fix の前）。
  中身は英語版 v1.0.5（roms/journey_v105.gba、CRC32 D7AA5389）と v1.0.4 をくらべて写したもの。
  v1.0.5 の ROM は組み立てには使わない（ちがう所はこのファイルに書いてある）。
  書く所はすべて、v1.0.4 の英語版（r.src）と同じ中身かを確かめてから書く。セーブの形は変えない。

  1. 野生の出現（9ばんどうろ・サファリゾーンの エリキテル など、v1.0.5 で変わった 87 の表と、なくなった 84 の枠）
  2. 進化：なつき進化の なつき度 160 → 220（Journey のルールの表）、あいぼうの ピカチュウ・イーブイ、メルタン
  3. フレンドリィショップ（16 店）に ゴールドスプレー・シルバースプレー・マックススプレー、
     タマムシデパートに わざマシン27・伝説と幻の メガストーン 10 こ（店の品の値段・バッジの表も）、
     クラフトに スプレー 3 つの レシピ
  4. 151 匹 つかまえると マサラタウンの オーキドはかせが ひかるおまもり をくれる
  5. ゲームコーナーの コインの係に「５０００コイン １００,０００円」
  6. ゲームコーナーの ポケモンの景品に ガラルの化石ポケモン 4 匹・イワンコ（マイペース）・クリムガン
  7. タマムシデパートの エレベーターに、たまに（1/256）出る人
  8. 新しい わざマシン（TM197〜226、道具の番号 984〜1013。道具の表は v105_save が のばす）の道具ボール 3 つ
     （トキワのもり・ポケモンやしき・イワヤマトンネル）と、タマムシデパート 2F の わざマシンの売り場（店の値段・バッジの表も のばす）
"""
import struct

R = 0x08000000

# ---------------------------------------------------------------- 日本語の文（v1.0.5 で新しい英語 → 日本語）
JP = {
    'Incredible! You’ve caught\\nevery Pokémon in Kanto!\\pTo celebrate this feat, please\\ntake this Shiny Charm!':
        'なんと！ カントーの ポケモンを\\nすべて つかまえたのか！\\pその おいわいに この\\nひかるおまもりを うけとって くれ！',
    '...': '……',
    '5000 Coins ¥100,000': '５０００コイン １００,０００円',
    'Rockruff Tempo': 'イワンコ マイペース',
    'Druddigon': 'クリムガン',
    'Dracozolt': 'パッチラゴン',
    'Arctozolt': 'パッチルドン',
    'Dracovish': 'ウオノラゴン',
    'Arctovish': 'ウオチルドン',
}
# コインの係の えらぶ窓（multichoice 0x31）。v1.0.4 の日本語版は 2 つめが「５００ Coins  円１０,０００」のままだったので そろえて書く
COIN_CHOICES = ('  ５０コイン    １,０００円', ' ５００コイン   １０,０００円', '５０００コイン １００,０００円')


# ---------------------------------------------------------------- 書くときの決まり
class _W:
    def __init__(self, r, enc, alloc_raw, tw):
        self.r, self.enc, self.alloc_raw, self.tw = r, enc, alloc_raw, tw
        self.n = 0
        self.data = 0       # 使ったデータの量

    def put(self, off, new, old):
        """off の中身が v1.0.4 の英語版（r.src）のままで old と同じことを確かめてから new を書く"""
        assert len(new) == len(old), hex(off)
        if bytes(self.r.src[off:off + len(old)]) != old:
            raise SystemExit('v105_data: %07X が v1.0.4 の中身でない（%s、予定 %s）' % (off, self.r.src[off:off + len(old)].hex(), old.hex()))
        if bytes(self.r.d[off:off + len(old)]) != old:
            raise SystemExit('v105_data: %07X は ほかの所で書きかえられている（%s）' % (off, self.r.d[off:off + len(old)].hex()))
        self.r.put(off, new)
        self.n += 1

    def put32(self, off, new, old):
        self.put(off, struct.pack('<I', new), struct.pack('<I', old))

    def raw(self, b):
        self.data += len(b)
        return self.alloc_raw(self.tw, b)

    def text(self, en):
        b = self.enc(JP[en])
        self.data += len(b) + 1
        return self.tw.alloc(b)

    def script(self, build):
        """build(base) → bytes（base は置く場所の ROM オフセット）。大きさを先に はかってから置く"""
        size = len(build(0x1000000))
        o = self.raw(b'\x00' * size)
        b = build(o)
        assert len(b) == size
        self.r.put(o, b)
        return o


def u16(d, o):
    return struct.unpack_from('<H', d, o)[0]


def u32(d, o):
    return struct.unpack_from('<I', d, o)[0]


# スクリプトの命令（pokeemerald-expansion の番号。tools_ja/script_guard.py の OPS と同じ）
def P(o):
    return struct.pack('<I', R + o)


def H(v):
    return struct.pack('<H', v)


lock, faceplayer, release, end, ret = b'\x6a', b'\x5a', b'\x6c', b'\x02', b'\x03'


def setflag(f): return b'\x29' + H(f)
def clearflag(f): return b'\x2a' + H(f)
def checkflag(f): return b'\x2b' + H(f)
def goto(o): return b'\x05' + P(o)
def call(o): return b'\x04' + P(o)
def goto_if(c, o): return b'\x06' + bytes([c]) + P(o)
def compare(v, x): return b'\x21' + H(v) + H(x)
def random(n): return b'\x8f' + H(n)
def loadword0(t): return b'\x0f\x00' + P(t)
def callstd(n): return b'\x09' + bytes([n])
def setorcopyvar(v, x): return b'\x1a' + H(v) + H(x)
def checkitem(i, n): return b'\x47' + H(i) + H(n)
def callnative(fn): return b'\x23' + struct.pack('<I', fn)
def checkcoins(v): return b'\xb3' + H(v)
def addcoins(n): return b'\xb4' + H(n)
def checkmoney(n): return b'\x92' + struct.pack('<I', n)
def removemoney(n): return b'\x91' + struct.pack('<I', n)
def playse(n): return b'\x2f' + H(n)


updatemoneybox, updatecoinsbox, hidemoneybox, hidecoinsbox = b'\x95', b'\xc2', b'\x94', b'\xc1'
EQ, NE, GE = 1, 5, 4
VAR_RESULT = 0x800D


# ================================================================ 1. 野生の出現
# (v1.0.4 の出現の表（{u8 さいてい, u8 さいこう, u16 ポケモン} の ならび）, [(番号, v1.0.4, v1.0.5)])
# 表の頭（0x1247C30〜、1 件 100 バイト・588 件）は v1.0.4 と v1.0.5 で同じ ならび。同じ表を いくつかの頭が指していても
# v1.0.5 で ぜんぶ同じに かわっているのを確かめた（くいちがいは なし）
WILD = [
    (0x125645C, [(7, '2e3d6702', '2e3dc802')]),
    (0x12564A0, [(7, '2e3d6702', '2e3dc802')]),
    (0x12564E4, [(7, '2e3d6702', '2e3dc802')]),
    (0x1256DE4, [(9, '202e6d02', '202e9400')]),
    (0x1256E28, [(9, '202e6d02', '202e9400')]),
    (0x1256E6C, [(9, '202e6d02', '202e9400')]),
    (0x1256EB0, [(9, '202e6d02', '202e9400')]),
    (0x125884C, [(11, '0f366d02', '0f369400')]),
    (0x12588DC, [(11, '0f366d02', '0f369400')]),
    (0x125896C, [(11, '0f366d02', '0f369400')]),
    (0x12589FC, [(11, '0f366d02', '0f369400')]),
    (0x1258A78, [(11, '0f366d02', '0f369400')]),
    (0x1258B08, [(11, '0f366d02', '0f369400')]),
    (0x1258B98, [(11, '0f366d02', '0f369400')]),
    (0x1259930, [(1, '2525c300', '25257d05')]),
    (0x12599C0, [(1, '2525c300', '25257d05')]),
    (0x1259A50, [(1, '1720c300', '17207d05')]),
    (0x1259AE0, [(1, '1720c300', '17207d05')]),
    (0x1259B70, [(1, '1720c300', '17207d05')]),
    (0x1259C00, [(1, '1720c300', '17207d05')]),
    (0x1259C90, [(1, '1720c200', '17207d05')]),
    (0x1259D20, [(1, '1720c200', '17207d05')]),
    (0x125A2C0, [(3, '161f1305', '161fb602')]),
    (0x125A3E0, [(3, '161f1305', '161fb602')]),
    (0x125A500, [(3, '161f1305', '161fb602')]),
    (0x125A620, [(3, '161f1205', '161fb602')]),
    (0x125A908, [(5, '36366900', '3636b602')]),
    (0x125A990, [(5, '0b116900', '0b11b602')]),
    (0x125AA18, [(5, '0b116900', '0b11b602')]),
    (0x125AAA0, [(5, '0b116800', '0b11b602')]),
    (0x125B644, [(1, '1a1a9402', '1a1adb02')]),
    (0x125B6A4, [(1, '0a109402', '0a10db02')]),
    (0x125B704, [(1, '0a109402', '0a10db02')]),
    (0x125B764, [(1, '0a109402', '0a10db02')]),
    (0x125B7C4, [(1, '0a109402', '0a10db02')]),
    (0x125B824, [(1, '0a109402', '0a10db02')]),
    (0x125B884, [(1, '0a109302', '0a10db02')]),
    (0x125B8E4, [(1, '0a109302', '0a10db02')]),
    (0x125BE88, [(1, '16161c00', '1616e802')]),
    (0x125BECC, [(1, '14141600', '1414e802')]),
    (0x125BF10, [(1, '03081c00', '0308e802')]),
    (0x125BF54, [(1, '06061600', '0606e802')]),
    (0x125BF98, [(1, '03081c00', '0308e802')]),
    (0x125BFDC, [(1, '06061600', '0606e802')]),
    (0x125C020, [(1, '03081b00', '0308e802')]),
    (0x125C064, [(1, '06061500', '0606e802')]),
    (0x125D158, [(8, '05234304', '05233700')]),
    (0x125D204, [(8, '05234304', '05233700')]),
    (0x125F974, [(2, '161e2e05', '161ed103')]),
    (0x125FA20, [(2, '161e5401', '161ed103')]),
    (0x125FACC, [(2, '1e1e2e05', '1e1ed103')]),
    (0x125FB78, [(2, '1e1e5401', '1e1ed103')]),
    (0x125FC24, [(2, '161e2e05', '161ed103')]),
    (0x125FCD0, [(2, '161e5401', '161ed103')]),
    (0x125FD7C, [(2, '161e2e05', '161ed103')]),
    (0x125FE28, [(2, '161e5301', '161ed103')]),
    (0x1260F18, [(1, '0d0d4b00', '0d0de802'), (3, '2a2a4300', '2a2a2f01'), (4, '0d112900', '0d11b401')]),
    (0x1260F5C, [(1, '0d0d4b00', '0d0de802'), (3, '20204300', '20202f01'), (4, '19192900', '1919b401')]),
    (0x1260FA0, [(1, '0d0d4b00', '0d0de802'), (3, '0d114300', '0d112f01'), (4, '19192900', '1919b401')]),
    (0x1260FE4, [(1, '0d0d4a00', '0d0de802'), (3, '0d114200', '0d112f01'), (4, '0d112900', '0d11b401')]),
    (0x1261028, [(1, '19194b00', '1919e802'), (3, '1c1c2a00', '1c1cb401')]),
    (0x126106C, [(1, '19194b00', '1919e802'), (3, '1c1c2a00', '1c1cb401')]),
    (0x12610B0, [(1, '19194b00', '1919e802'), (3, '10102a00', '1010b401')]),
    (0x12610F4, [(1, '10104a00', '1010e802'), (3, '10102900', '1010b401')]),
    (0x1261AC8, [(2, '20201300', '20205d02')]),
    (0x1261B0C, [(2, '20201300', '20205d02')]),
    (0x1261B50, [(2, '20201300', '20205d02')]),
    (0x1261B94, [(2, '20201300', '20205d02')]),
    (0x12635C0, [(5, '05237700', '0523d103')]),
    (0x1263628, [(5, '050f7700', '050fd103')]),
    (0x1263690, [(5, '05237700', '0523d103')]),
    (0x12636F8, [(5, '050f7700', '050fd103')]),
    (0x1263744, [(5, '05237600', '0523d103')]),
    (0x12637AC, [(5, '050f7600', '050fd103')]),
    (0x1263814, [(5, '05237600', '0523d103')]),
    (0x126387C, [(5, '050f7600', '050fd103')]),
    (0x12645C0, [(6, '0610db02', '06101100')]),
    (0x1266028, [(10, '34436d02', '34439400')]),
    (0x12660B8, [(10, '34436d02', '34439400')]),
    (0x1266148, [(10, '34436d02', '34439400')]),
    (0x12661D8, [(10, '34436d02', '34439400')]),
    (0x126635C, [(11, '2e3d6d02', '2e3d9400')]),
    (0x12663D0, [(11, '2e3d6d02', '2e3d9400')]),
    (0x1266460, [(11, '2e3d6d02', '2e3d9400')]),
    (0x12664A4, [(9, '05234304', '05233700')]),
    (0x12664D4, [(3, '1e374304', '1e373700')]),
    (0x12664F0, [(11, '2e3d6d02', '2e3d9400')]),
]
WILD_DROP = [
    0x124AE38, 0x124AE68, 0x124AE80, 0x124AE9C, 0x124AECC, 0x124AEE4, 0x124AF00, 0x124AF30, 0x124AF48, 0x124AF64,
    0x124AF94, 0x124AFAC, 0x124ECB8, 0x124ECC0, 0x124ECE8, 0x124ECF0, 0x124ED00, 0x124ED08, 0x124ED1C, 0x124ED24,
    0x124ED4C, 0x124ED54, 0x124ED64, 0x124ED6C, 0x124ED80, 0x124ED88, 0x124EDB0, 0x124EDB8, 0x124EDC8, 0x124EDD0,
    0x124EDE4, 0x124EDEC, 0x124EE14, 0x124EE1C, 0x124EE2C, 0x124EE34, 0x124EE48, 0x124EE50, 0x124EE78, 0x124EE80,
    0x124EE90, 0x124EE98, 0x124EEAC, 0x124EEB4, 0x124EEDC, 0x124EEE4, 0x124EEF4, 0x124EEFC, 0x124EF10, 0x124EF18,
    0x124EF40, 0x124EF48, 0x124EF58, 0x124EF60, 0x124EF74, 0x124EF7C, 0x124EFA4, 0x124EFAC, 0x124EFBC, 0x124EFC4,
    0x124EFD8, 0x124EFE0, 0x124F008, 0x124F010, 0x124F020, 0x124F028, 0x124F03C, 0x124F044, 0x124F06C, 0x124F074,
    0x124F084, 0x124F08C, 0x124F0A0, 0x124F0A8, 0x124F0D0, 0x124F0D8, 0x124F0E8, 0x124F0F0, 0x124F104, 0x124F10C,
    0x124F134, 0x124F13C, 0x124F14C, 0x124F154
]
FRIEND_220 = [
    0xA2AF48, 0xA2C514, 0xA2F260, 0xA2F4B8, 0xA2FFD4, 0xA3022C, 0xA30E98, 0xA3181C, 0xA33110, 0xA332A4, 0xA337CC,
    0xA33B0C, 0xA33B24, 0xA33B3C, 0xA34138, 0xA350F4, 0xA354A0, 0xA355D0, 0xA356FC, 0xA359D8
]
EVO = {
    0x328: ([(2, 0, 809, '0700b901000000002700000000000000'), (3, 441, 809, '')], 'ffff00000000000000000000'),
    0x5CF: ([(3, 213, 26, '26000700000000002700000000000000'), (3, 164, 958, '')], 'ffff00000000000000000000'),
    0x5D0: ([(3, 213, 135, ''), (3, 212, 134, ''), (3, 211, 136, ''), (1, 0, 700, '0300dc000000000017001300000000002700000000000000'), (1, 0, 196, '0300dc000000000002000300000000002700000000000000'), (1, 0, 197, '0300dc000000000001000300000000002700000000000000'), (1, 0, 470, '11000b18000000002700000000000000'), (3, 214, 470, ''), (1, 0, 471, '11005318000000002700000000000000'), (3, 215, 471, '')], 'ffff00000000000000000000'),
}


def patch_wild(w):
    n = 0
    for arr, ch in WILD:
        for q, old, new in ch:
            w.put(arr + 4 * q, bytes.fromhex(new), bytes.fromhex(old))
            n += 1
    for slot in WILD_DROP:          # v1.0.5 で なくなった 水・つりの枠（頭の中のポインタを 0 に）
        old = bytes(w.r.src[slot:slot + 4])
        assert R <= u32(old, 0) < R + 0x2000000, hex(slot)
        w.put(slot, b'\x00' * 4, old)
        n += 1
    return n


# ================================================================ 2. 進化
SPECIES_INFO = 0x9C53AC - 0x2C     # gSpeciesInfo（1 件 0x108 バイト。名前が +0x2C、進化の表のポインタが +0xA0）
EVO_PTR = 0x2C + 0x74


def patch_evo(w):
    n = 0
    for o in FRIEND_220:            # {IF_MIN_FRIENDSHIP(3), 160} → 220
        w.put(o, b'\x03\x00\xdc\x00', b'\x03\x00\xa0\x00')
        n += 1
    for sp, (evos, term) in EVO.items():
        rows = b''
        for m, par, t, cond in evos:
            c = w.raw(bytes.fromhex(cond)) + R if cond else 0
            rows += struct.pack('<HHHHI', m, par, t, 0, c)
        p = w.raw(rows + bytes.fromhex(term))
        w.put32(SPECIES_INFO + 0x108 * sp + EVO_PTR, R + p, 0)
        n += 1
    return n


# ================================================================ 3. 店
# 店の品の表（0xF99788 からの 34 件：スクリプトの pokemart が指す表と同じもの。プログラムがこの表で店をさがす）
MART_TABLE = 0xF99788
LURES = [0x75, 0x76, 0x77]          # ゴールドスプレー・シルバースプレー・マックススプレー
MEGA = [0x131, 0x132, 0x14A, 0x14B, 0x357, 0x358, 0x354, 0x152, 0x365, 0x359]
MART_ADD = {
    # 品の表（v1.0.4）: (足す品, 前に入れる品（None は うしろ）)
    0x3AB988: (LURES, None), 0x3AD44C: (LURES, None), 0x3AF21C: (LURES, None), 0x3B1E30: (LURES, None),
    0x3B0BE8: (LURES, None), 0x3BBDAC: (LURES, None), 0x3C3394: (LURES, None), 0x3C0350: (LURES, None),
    0x3CC468: (LURES, None), 0x3CD14C: (LURES, None), 0x3CDA3C: (LURES, None), 0x3C902C: (LURES, None),
    0x3C0454: (LURES, None), 0x391B70: (LURES, None), 0x3B322C: (LURES, None), 0x3A0CB4: (LURES, None),
    0x3B3BC4: (MEGA, None),                 # タマムシデパート 4F（メガストーンの売り場）
    0x3B39F0: ([0x260], 0x261),             # タマムシデパート 2F（わざマシン）：わざマシン27 を 25 と 28 の間に
}
# 新しい わざマシン（道具の番号 984〜1013。v105_save が道具の表に足す）を うしろに足す店（v1.0.5 と同じ）
MART_TM = {
    0x3B39F0: [0x3DC, 0x3DD, 0x3DE, 0x3DF, 0x3E1, 0x3E2, 0x3E5, 0x3E6, 0x3E9],
    0x3B3A58: [0x3E8, 0x3EA, 0x3EC, 0x3ED, 0x3EE, 0x3EF, 0x3F0, 0x3F3],
    0x3B3A9C: [0x3F1, 0x3F2, 0x3F4, 0x3F5],
}
# 品の値段・バッジの表（0xF99810 から 道具ごとに 8 バイト：u32 値段、u8 バッジの数、u8 1、u16 0）
ITEM_SHOP = 0xF99810
ITEM_SHOP_NEW = {0x75: (400, 1), 0x76: (700, 3), 0x77: (900, 5), 0x260: (2000, 1)}
ITEM_SHOP_NEW.update({i: (25000, 8) for i in MEGA})
# 新しい わざマシンの値段・バッジ（v1.0.5 の表から）
ITEM_SHOP_NEW.update({988: (4500, 4), 989: (3500, 3), 990: (5000, 5), 991: (3500, 3), 993: (4000, 4), 994: (3000, 2),
                      997: (2500, 1), 998: (3000, 2), 1000: (5000, 5), 1001: (4000, 4), 1002: (4500, 4), 1004: (4000, 4),
                      1005: (4000, 4), 1006: (3000, 2), 1007: (3500, 3), 1008: (3500, 3), 1009: (3500, 3),
                      1010: (3000, 2), 1011: (3000, 2), 1012: (4000, 4), 1013: (4500, 5)})
ITEM_SHOP_N = 984          # v1.0.4 の表の数（これより大きい道具は バッジ 9 あつかいで 売らない）
ITEM_SHOP_N_NEW = 1016     # のばしたあと（道具 0〜1013 ＋ 2。0xFE << 2）
# 表の先頭を指す定数（v1.0.4）。表の数（movs #0xF6 → #0xFE、0x22F9FC など）と「道具 − 1 が 0x3D6 まで」（0x22FAA4）は
# v105_save が ほかの道具の表と いっしょに のばすので、ここでは表だけを 1016 件に のばして置きかえる
ITEM_SHOP_LITS = (0x22FA18, 0x22FAA8, 0x22FB88, 0x22FBB0)


def patch_marts(w):
    r, n = w.r, 0
    tab = [u32(r.src, MART_TABLE + 4 * k) - R for k in range(34)]
    for old in MART_TM:
        MART_ADD.setdefault(old, ([], None))
    for old, (add, before) in MART_ADD.items():
        items = []
        o = old
        while u16(r.src, o):
            items.append(u16(r.src, o))
            o += 2
        k = items.index(before) if before is not None else len(items)
        assert not set(add) & set(items)
        items[k:k] = add
        items += MART_TM.get(old, [])
        new = w.raw(b''.join(struct.pack('<H', x) for x in items) + b'\x00\x00')
        # スクリプトの pokemart（0x86）と 店の表 の 2 か所だけが指している
        refs = []
        b = struct.pack('<I', R + old)
        i = r.src.find(b)
        while i >= 0:
            refs.append(i)
            i = r.src.find(b, i + 1)
        assert len(refs) == 2 and r.src[refs[0] - 1] == 0x86 and refs[1] == MART_TABLE + 4 * tab.index(old), \
            (hex(old), [hex(x) for x in refs])
        for x in refs:
            w.put32(x, R + new, R + old)
        n += 1
    # 値段・バッジの表を のばして写す（v1.0.4 の 984 件 ＋ 新しい わざマシンの分）
    tab = bytearray(r.src[ITEM_SHOP:ITEM_SHOP + 8 * ITEM_SHOP_N] + b'\x00' * (8 * (ITEM_SHOP_N_NEW - ITEM_SHOP_N)))
    for item, (price, badges) in ITEM_SHOP_NEW.items():
        assert tab[8 * item:8 * item + 8] == b'\x00' * 8, hex(item)
        tab[8 * item:8 * item + 8] = struct.pack('<IBBH', price, badges, 1, 0)
        n += 1
    new = w.raw(bytes(tab))
    for lit in ITEM_SHOP_LITS:
        w.put32(lit, R + new, R + ITEM_SHOP)
    return n


# クラフトの レシピ（道具ごとの表 0x57C640：{レシピのポインタ, u8 数, u8 なかま, u16 0}、レシピは 1 つ 24 バイト）
# v1.0.5 で スプレー 3 つの レシピが ふえた（ほかの レシピは v1.0.4 と同じ）
RECIPES = 0x57C640
RECIPES_NEW = {
    0x75: ('01040000', '990004020000230023000000000000000000040000000100'),   # ゴールドスプレー
    0x76: ('01040000', '750075000000990004020000000000000000020000000300'),   # シルバースプレー
    0x77: ('01040000', '76007600000099000b020000000000000000020000000500'),   # マックススプレー
}


def patch_recipes(w):
    for item, (head, rec) in RECIPES_NEW.items():
        p = w.raw(bytes.fromhex(rec))
        w.put(RECIPES + 8 * item, struct.pack('<I', R + p) + bytes.fromhex(head), b'\x00' * 8)
    return len(RECIPES_NEW)


# ================================================================ 4. ひかるおまもり（オーキドはかせの研究所）
SB1_PTR = 0x030054DC        # gSaveBlock1Ptr
DEX_OWNED = 0x360D          # SaveBlock1 の中の つかまえた ポケモンの フラグ（v1.0.4 の special 0x24C 0x81DAA70 と同じ）
SPECIAL_VAR_RESULT = 0x02004832     # gSpecialVar_Result（GetVarPointer 0x8138F50 の表 0x82EA740 の 0xD 番）
SHINY_CHARM = 0x2B3
OAK_CALL = 0x3A7EA6         # オーキドに話しかけたとき（ずかんの話）：call 0x841C037 → ずかんの話 ＋ ひかるおまもり


def patch_shiny_charm(w):
    r = w.r
    # カントーの 151 匹（ぜんこく図鑑 1〜151）を ぜんぶ つかまえていれば gSpecialVar_Result = 1（v1.0.5 の special 0x24D と同じ）
    fn = r.add_code('''
        push {r4, lr}
        ldr r3, =0x%X
        ldr r3, [r3]
        ldr r2, =0x%X
        adds r3, r3, r2
        movs r0, #0
        movs r4, #1
    1:
        lsrs r1, r0, #3
        ldrb r1, [r3, r1]
        movs r2, #7
        ands r2, r0
        lsrs r1, r2
        lsls r1, r1, #31
        bne 2f
        movs r4, #0
        b 3f
    2:
        adds r0, #1
        cmp r0, #151
        bne 1b
    3:
        ldr r3, =0x%X
        strh r4, [r3]
        movs r0, #0
        pop {r4}
        pop {r1}
        bx r1
        .ltorg
    ''' % (SB1_PTR, DEX_OWNED, SPECIAL_VAR_RESULT))
    txt = w.text('Incredible! You’ve caught\\nevery Pokémon in Kanto!\\pTo celebrate this feat, please\\ntake this Shiny Charm!')
    old = u32(r.src, OAK_CALL + 1) - R
    assert r.src[OAK_CALL] == 0x04 and old == 0x41C037

    def build(b):
        s = call(old)
        sub = b + len(s) + 6           # call の あと return（1）＋ call（5）
        s += call(sub) + ret
        assert b + len(s) == sub
        out = b + len(s) + 52          # うしろの return の場所（下の body の大きさ）
        body = (checkitem(SHINY_CHARM, 1) + compare(VAR_RESULT, 1) + goto_if(EQ, out) +
                callnative(R + fn + 1) + compare(VAR_RESULT, 0) + goto_if(EQ, out) +
                loadword0(txt) + callstd(4) + setorcopyvar(0x8000, SHINY_CHARM) + setorcopyvar(0x8001, 1) + callstd(0))
        assert b + len(s) + len(body) == out
        return s + body + ret
    new = w.script(build)
    w.put32(OAK_CALL + 1, R + new, R + old)
    return 1


# ================================================================ 5. ゲームコーナーの コイン（5,000 まい）
COIN_SCRIPT = 0x3B6708      # 係の人（タマムシの ゲームコーナー (10,14) の 2 番）
COIN_MC = 0x3B6733          # multichoicedefault 0xF 0 0x31 0 0
COIN_ELSE = 0x3B6754        # goto 0x3B6805（「いらない」）
MC_LISTS = 0xF954B0         # gMultichoiceLists（{ポインタ, 数} の 163 件）


def patch_coins(w):
    r = w.r
    assert r.src[COIN_MC:COIN_MC + 6] == bytes.fromhex('700f00310000')
    assert r.src[COIN_ELSE:COIN_ELSE + 5] == goto(0x3B6805)
    # えらぶ窓：5,000 まいを足す（窓が広くなるので 左の はしを 0xF → v1.0.5 と同じ 0xD より左に）
    ent = MC_LISTS + 8 * 0x31
    old_list = u32(r.src, ent) - R
    assert r.src[ent + 4] == 3
    exit_ptr = u32(r.d, old_list + 16)
    rows = b''
    for t in COIN_CHOICES:
        b = w.enc(t)
        w.data += len(b) + 1
        rows += struct.pack('<II', R + w.tw.alloc(b), 0)
    rows += struct.pack('<II', exit_ptr, 0)
    lst = w.raw(rows)
    w.put32(ent, R + lst, R + old_list)
    w.put(ent + 4, b'\x04', b'\x03')
    w.put(COIN_MC + 1, bytes([COIN_LEFT]), b'\x0f')
    # 3 つめ（5,000 まい）：v1.0.5 と同じ（コインが 4999 より多いと「いっぱい」、100,000 円）
    full, nomoney = 0x3B6811, 0x3B67F9
    thanks = u32(r.d, 0x3B67AC + 2) - R        # 「ありがとう ございます！ コインを どうぞ！」（日本語にした文）

    def build(b):
        buy = b + 16
        s = compare(0x8000, 2) + goto_if(EQ, buy) + goto(0x3B6805)
        assert b + len(s) == buy
        s += (checkcoins(0x4001) + compare(0x4001, 5000) + goto_if(GE, full) +
              checkmoney(100000) + compare(VAR_RESULT, 0) + goto_if(EQ, nomoney) +
              addcoins(5000) + removemoney(100000) + updatemoneybox + updatecoinsbox + playse(0x5F) +
              loadword0(thanks) + callstd(4) + hidemoneybox + hidecoinsbox + release + end)
        return s
    new = w.script(build)
    w.put(COIN_ELSE, goto(new), goto(0x3B6805))
    return 1


COIN_LEFT = 0xB


# ================================================================ 6. ゲームコーナーの ポケモンの景品
# 景品の表（1 件 12 バイト：u16 ポケモン、u16 コイン、u8 レベル、u8 売り場（1=とくべつ 2=じゅんでんせつ）、u16 0、名前の文）
MON_PRIZES = 0x982A18
MON_PRIZES_N = 25
MON_PRIZE_LITS = (0x1C18C8, 0x1C1714, 0x1C1958, 0x1C1AE0)    # 表を指す定数（はじめの 1 つは 表＋5）
# v1.0.5 の ならび（v1.0.4 にあるものは ポケモンの番号で写す。新しいものは (ポケモン, コイン, レベル, 売り場, 名前)）
MON_PRIZES_V105 = [
    0x443, (0x494, 2500, 20, 1, 'Rockruff Tempo'), 0x2E5, 0x491, 0x492, 0x493, 0x366, 0x36A, 0x306, 0x30A, 0x2BD, 0x267,
    0x30C, (0x26D, 4200, 30, 1, 'Druddigon'), 0x30B, 0x5CF, 0x5D0,
    (0x370, 4000, 30, 1, 'Dracozolt'), (0x371, 4000, 30, 1, 'Arctozolt'),
    (0x372, 4000, 30, 1, 'Dracovish'), (0x373, 4000, 30, 1, 'Arctovish'),
    0x93, 0xF6, 0x173, 0x176, 0x1BB, 0x279, 0x2C0, 0x30E, 0x375, 0x56C,
]


def patch_mon_prizes(w):
    r = w.r
    old = {}
    for k in range(MON_PRIZES_N):
        e = bytes(r.d[MON_PRIZES + 12 * k:MON_PRIZES + 12 * k + 12])
        old[u16(e, 0)] = e
    rows = b''
    for x in MON_PRIZES_V105:
        if isinstance(x, int):
            rows += old.pop(x)
        else:
            sp, coins, lv, sec, nm = x
            rows += struct.pack('<HHBBHI', sp, coins, lv, sec, 0, R + w.text(nm))
    assert not old
    n = len(MON_PRIZES_V105)
    new = w.raw(rows)
    for lit, add in zip(MON_PRIZE_LITS, (5, 0, 0, 0)):
        w.put32(lit, R + new + add, R + MON_PRIZES + add)
    # 件数（25）を 31 に：一覧を作る所 0x81C1788（終わり = 表＋5＋0x12C、番号 1〜25）、えらんだ所 0x81C18E6・0x81C196C（番号 0〜24）
    w.put(0x1C17AE, bytes([(12 * n - 0xFF), 0x30]), b'\x2d\x30')      # adds r0, #0x2D（＋0xFF）→ 12×31−0xFF
    w.put(0x1C17FA, bytes([n + 1, 0x2D]), b'\x1a\x2d')                # cmp r5, #26 → #32
    w.put(0x1C1830, bytes([n + 1, 0x2D]), b'\x1a\x2d')
    w.put(0x1C18EC, bytes([n - 1, 0x2C]), b'\x18\x2c')                # cmp r4, #24 → #30
    w.put(0x1C197A, bytes([n - 1, 0x2C]), b'\x18\x2c')
    return n


# ================================================================ 7. タマムシデパートの エレベーター (10,6) の人
ELEV = (10, 6)
ELEV_HDR = 0x133B438
ELEV_EV = 0x1280368
# v1.0.5 の人（24 バイト。スクリプトは あとで入れる）：番号 1、見た目 0x13C、(4,3)、フラグ 1（ふだんは かくれている）
ELEV_OBJ = bytes.fromhex('013c0100040003000308000000000000000000000100ffff')


def patch_elevator_npc(w):
    r = w.r
    assert r.src[ELEV_EV:ELEV_EV + 4] == b'\x00\x02\x00\x02' and u32(r.src, ELEV_EV + 4) == 0
    ms_old = u32(r.src, ELEV_HDR + 8)
    assert r.src[ms_old - R] == 0
    t = w.text('...')
    talk = w.script(lambda b: lock + faceplayer + setflag(0x20) + loadword0(t) + callstd(4) + release + end)

    def onload(b):
        e = b + 32
        s = (setflag(1) + checkflag(0x20) + goto_if(EQ, e) + random(0x100) + compare(VAR_RESULT, 0) + goto_if(NE, e) +
             clearflag(1) + setflag(0x20))
        assert b + len(s) == e
        return s + end
    load = w.script(onload)
    obj = bytearray(ELEV_OBJ)
    struct.pack_into('<I', obj, 16, R + talk)
    objs = w.raw(bytes(obj))
    mst = w.raw(b'\x03' + P(load) + b'\x00')
    w.put(ELEV_EV, b'\x01', b'\x00')
    w.put32(ELEV_EV + 4, R + objs, 0)
    w.put32(ELEV_HDR + 8, R + mst, ms_old)
    return 1


# ================================================================ 8. 新しい わざマシンの道具ボール（わざマシン 226 個ができてから）
# (マップの頭, 名前, 道具, フラグ, 場所)。道具は v105_save が足した わざマシン（984 = わざマシン197）
NEW_TM_BALLS = [
    (0x13393A0, 'Viridian Forest', 0x3E0, 0x4D0, (29, 54)),     # トキワのもり：わざマシン205
    (0x1339A14, 'Pokémon Mansion', 0x3E7, 0x4D2, (7, 6)),       # ポケモンやしき：わざマシン212
    (0x1339C7C, 'Rock Tunnel', 0x3D8, 0x4D1, (5, 29)),          # イワヤマトンネル：わざマシン197
]


def patch_new_tm_balls(w):
    """人の表を うしろに 1 人足した形で あき領域に写し、数を 1 ふやす"""
    r = w.r
    for h, _, item, flag, (x, y) in NEW_TM_BALLS:
        ev = u32(r.src, h + 4) - R
        cnt = r.src[ev]
        old = u32(r.src, ev + 4) - R
        script = w.script(lambda b: setorcopyvar(0x8000, item) + setorcopyvar(0x8001, 1) + callstd(1) + end)
        lid = max(r.d[old + 24 * k] for k in range(cnt)) + 1
        # v1.0.5 と同じ形（見た目 0x3B の道具ボール、うごかない、0x11）
        obj = bytes([lid]) + b'\x3b\x00\x00' + struct.pack('<hh', x, y) + b'\x03\x08\x11\x00' + b'\x00' * 4 + \
            P(script) + struct.pack('<H', flag) + b'\xff\xff'
        new = w.raw(bytes(r.d[old:old + 24 * cnt]) + obj)
        w.put(ev, bytes([cnt + 1]), bytes([cnt]))
        w.put32(ev + 4, R + new, R + old)
    return len(NEW_TM_BALLS)


# ================================================================ まとめ
def patch(r, enc, alloc_raw, tw):
    w = _W(r, enc, alloc_raw, tw)
    code0 = r.code
    parts = [
        ('野生の出現', patch_wild),
        ('進化', patch_evo),
        ('店', patch_marts),
        ('クラフト', patch_recipes),
        ('ひかるおまもり', patch_shiny_charm),
        ('コイン 5,000 まい', patch_coins),
        ('ポケモンの景品', patch_mon_prizes),
        ('エレベーターの人', patch_elevator_npc),
        ('わざマシンの道具ボール', patch_new_tm_balls),
    ]
    out = []
    for name, f in parts:
        out.append('%s %d' % (name, f(w)))
    print('  v105_data: %s（プログラム %d バイト、データ %d バイト）' % ('、'.join(out), r.code - code0, w.data))
    return w.n
