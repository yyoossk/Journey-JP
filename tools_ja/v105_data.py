"""v1.0.5 の機能を v1.0.4 の日本語版に足す（v105_data：データ・スクリプトだけで足せるもの）

  build.py から  v105_data.patch(r, enc, alloc_raw, tw)  で呼ぶ（ptr_audit_fix の前）。
  中身は英語版 v1.0.5（roms/journey_v105.gba、CRC32 D7AA5389）と v1.0.4 をくらべて写したもの。
  v1.0.5 の ROM は組み立てには使わない（ちがう所はこのファイルに書いてある）。
  書く所はすべて、v1.0.4 の英語版（r.src）と同じ中身かを確かめてから書く。セーブの形は変えない。

  1. 野生の出現（9ばんどうろ・サファリゾーンの エリキテル など、v1.0.5 で変わった 87 の表と、なくなった 84 の枠）
  2. 進化：なつき進化の なつき度 160 → 220（Journey のルールの表）、あいぼうの ピカチュウ・イーブイ（ふつうの表と Journey のルールの表）、メルタン
  3. フレンドリィショップ（16 店）に ゴールドスプレー・シルバースプレー・マックススプレー、
     タマムシデパートに わざマシン27・伝説と幻の メガストーン 10 こ（店の品の値段・バッジの表も）、
     クラフトに スプレー 3 つの レシピ
  4. 151 匹 つかまえると マサラタウンの オーキドはかせが ひかるおまもり をくれる
  5. ゲームコーナーの コインの係に「５０００コイン １００,０００円」
  6. ゲームコーナーの ポケモンの景品に ガラルの化石ポケモン 4 匹・イワンコ（マイペース）・クリムガン
  7. タマムシデパートの エレベーターに、たまに（1/256）出る人
  8. 新しい わざマシン（TM197〜226、道具の番号 984〜1013。道具の表は v105_save が のばす）の道具ボール 3 つ
     （トキワのもり・ポケモンやしき・イワヤマトンネル）と、タマムシデパート 2F の わざマシンの売り場（店の値段・バッジの表も のばす）
  9. タマゴわざ（第8・第9世代・Legends Z-A の分。222 しゅるい）
"""
import struct

R = 0x08000000

# ---------------------------------------------------------------- 日本語の文（v1.0.5 で新しい英語 → 日本語）
JP = {
    'Incredible! You’ve caught\\nevery Pokémon in Kanto!\\pTo celebrate this feat, please\\ntake this Shiny Charm!':
        'なんと！ カントーの ポケモンを\\nすべて つかまえたのか！\\pその おいわいに この\\nひかるおまもりを うけとって くれ！',
    '...': '……',
    '5000 Coins ¥100,000': '５０００コイン １０００００円',
    'Rockruff Tempo': 'イワンコ マイペース',
    'Druddigon': 'クリムガン',
    'Dracozolt': 'パッチラゴン',
    'Arctozolt': 'パッチルドン',
    'Dracovish': 'ウオノラゴン',
    'Arctovish': 'ウオチルドン',
}
# コインの係の えらぶ窓（multichoice 0x31）。v1.0.4 の日本語版は 2 つめが「５００ Coins  円１０,０００」のままだったので そろえて書く
COIN_CHOICES = ('  ５０コイン   １０００円', '  ５００コイン １００００円', ' ５０００コイン １０００００円')   # 区切りの「,」は 日本語の字で「.」に見える。窓の 左はしを v1.0.5 と同じ 0xD にするため 空白を へらした（0xB では おかねの まどに 重なる）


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
SPECIES_INFO = 0x9C53AC - 0x2C - 0x108     # gSpeciesInfo（0 番から。1 件 0x108 バイト。名前が +0x2C、進化の表のポインタが +0xA0）
EVO_PTR = 0x2C + 0x74
# Journey のルールの時の 進化の表（0x81919F0：idx = EVO_T16[種族] → EVO_T32[idx]。表が 0 だと 進化しない）。
# v1.0.4 は あいぼうの ピカチュウ（1487）・イーブイ（1488）の EVO_T32 が 0。v1.0.5 は 2 つに
# ピカチュウ（25）・イーブイ（133）と 同じ表を入れた（中身が同じ。EVO_T16 は v1.0.4 と v1.0.5 で 全部 同じ）
EVO_T16 = 0x93FE64
EVO_T32 = 0x8D8298
EVO_T32_COPY = {1487: 25, 1488: 133}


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
    for sp, like in EVO_T32_COPY.items():
        assert u16(w.r.src, EVO_T16 + 2 * sp) == sp and u16(w.r.src, EVO_T16 + 2 * like) == like
        tab = u32(w.r.src, EVO_T32 + 4 * like)
        assert R <= tab < R + 0x2000000
        w.put32(EVO_T32 + 4 * sp, tab, 0)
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
    # えらぶ窓：5,000 まいを足す（窓が広くなるので 左の はしを 0xF → v1.0.5 と同じ 0xD に。0xD より左は おかねの まどに 重なる）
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


COIN_LEFT = 0xD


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


# ================================================================ 9. タマゴわざ（タマゴわざの係・タマゴで おぼえる わざ）
# v1.0.5 で 第8・第9世代・Legends Z-A の タマゴわざを足した（222 しゅるい）。gSpeciesInfo の +0xA0（名前から +0x70）の表を
# 新しい表に付けかえる（同じ ならびのものは 1 つにまとめる）
EGG_PTR = 0x2C + 0x70
EGG = {    # v1.0.5 の タマゴわざ：(ポケモン, ...) : わざの番号の ならび（u16 を 4 けたの 16 進で）
    (0x1,): '008200CC00500159014000AE0113010B008501B501B6007C00CB00CA0244005C',
    (0x4,): '00BB00F6002C00C800FB015D00F2019700E8018A004401960108013A020D001100E7',
    (0x7,): '00F30072003600C100AF011F012C0119014A00FC018801C50143016A0196018C02CF',
    (0x1B,): '00AF004400E500E801320190015500CB01F201AF023301D400BD',
    (0x1D,): '003000320024007400CC004400FB00E4008200E7015600CB01F202570131',
    (0x20,): '00440032003000240085005D00FB018501C900E7015600CB01F2025700200025',
    (0x25,): '00B9005F00AF00B4003201500101018A01460180012201FA021D01BD026001E80106002E0169',
    (0x29,): '006200E400B90010001200AE01A1005F01AC019D00CA00D301B002570011',
    (0x2B,): '004B00AF00EB00CC01130141012A0122010B01EF02770049',
    (0x30,): '00E2006700CA0144006100EA018601C20122011D01DC01DA',
    (0x32,): '00B9006700F600E400FB00FD01AA013600B3001D00CB0203010601D4',
    (0x34, 0x5D6,): '00B400CC005F00850112013C00AF018301820027012100E701EC0157',
    (0x38,): '00C10060004400B300FB01170109017200E3010800D60190028400AE00B4',
    (0x3A,): '002200F200250053015001010026018A00EA015700E700180172028502F9',
    (0x3C,): '00360096003D007200AA015A012D0155011F011B00E300CB0160014A',
    (0x3F,): '00E30070011A000700090008017B0181011D01D6017701F60281005D0115',
    (0x42,): '0060001B00E301090044017200070009000801A2017B01E4011A014101F50042',
    (0x45,): '00E300EB008D01130159018401410137014B016B00CA01F301B601EB023202770185',
    (0x4A,): '0005014F016700AF00AE010801AF00CB01DB01D500DF',
    (0x53,): '00D300C100770010006200AF012900AE015700BD0190015C01170163017801ED026F0203016C008F',
    (0x54,): '00620030007200B900AF011B0077019D016B01740012008F',
    (0x5A,): '003D0024007000E50067014D0155015E0160018801A3002902CF',
    (0x5C,): '009500C3007201360120000700080009003200B801F3007B0201005C',
    (0x5F,): '00AF014F006F00CD015E01AF01E401BE023301D5020D01C9',
    (0x62,): '0072008500AF0015011A014100F6006100CB01F2007501F60167019000A3',
    (0x66,): '00EB00EC00F6011300AE010B017D01B5018000CA011D016B014F0244004D004F004E',
    (0x68,): '00F600BB0067008200C3001801BA00C500CB01F200AE002B',
    (0x6F,): '00F200B3004400DE00AE0132019701A701A801A6008200E701AF0233017001D6018D',
    (0x76,): '003C0072003800D6012C00BD01910022015500820144016F',
    (0x7A,): '00F8005F006600FC010F006D0166012A01A101D701DE00C402810141',
    (0x7B,): '004400E2000D00B300CB013E0195019001B000D301F5016C',
    (0x7F, 0x394,): '001F00AF00B900620172016C017E01C201140025',
    (0x83, 0x5DA,): '00C10141011F015D00AE00D6002000F600FA005A019601A300F8023D0273',
    (0x85, 0x5D0, 0x5DB,): '00CC00AF00CB00AE0141011101190139015700C5016B01F401E501BD001800BD',
    (0x8A,): '003D003E00150030007200BF011A017A0186014A0075016000FA0201002C0141',
    (0x8C,): '003D003E00E500AF011A006D015500C4006700CA00C100240048',
    (0x8F, 0x5DC,): '007A00CC002600AE005A001200E40044016B01EF02320264017C',
    (0x9B,): '009A006200B3002500C101570150013200260018018A0146010B01E100AE',
    (0x9E,): '00F20025003800F6012C015A000800E8015D01C50139014F016001040044',
    (0xA1,): '002600E400A3007400B3010F0112018300CC0157016B00E701BD02600328',
    (0xAA,): '00AF00670085003C00FA00610036015F016A016001E70185',
    (0xAE,): '00C300D900B90111013901830157016400D601BD0182024501F900CD',
    (0xAF,): '00D90077004000C100F801A10177017D0146012201F400EA014C',
    (0xB3,): '002400220067013C010C0104001C00E701EF00610256025C020F',
    (0xB7,): '00D9008500F800BB00C3003001C50114011F0022015A014A0125017F002F01E70141',
    (0xB9, 0x1B6,): '0078001D006A006F00CD014801BE00AE00CB018D',
    (0xBB,): '005D00E300260085010E01380184021A019200CB0244027701DC019F',
    (0xBE,): '0044006700E4006100B40015000300FB00FC015701540117019F01F5021D00E7',
    (0xCB,): '0024008500C100F800FB01110115001800F3000D011D012200D40281029401F600FD',
    (0xCE,): '007500F6002C001D013600AE0178011500AD0061012200D601FA01910183',
    (0xD1,): '007600B900D900F200D700AD0109017201A701A801A6010800260066013900440202',
    (0xD3,): '00AF0072003D00300136014401C50160016A01EB02FF0078',
    (0xD5,): '00E6011A010E016F014800BD0033015E02030157006F0263005C',
    (0xD6, 0x39C,): '006A007500AF011700E400260045010800E0015E016C01900024',
    (0xD8,): '00F200240045004400E80139011900D600EE00260172019000BB01F2024700D2',
    (0xE1,): '003E006200F8009600E5012D01A4000800FC020400C4023D00C200BF004402910106',
    (0xE2,): '00EF003800720015012C00F3015A009601D50085006D016E',
    (0xE3,): '004100E40012008F00AE019D0174018101BE00CB013A016C01900163',
    (0xEA,): '00B40032002C01460025001801AC00E0012C0063017E02F4',
    (0xEC,): '00E5008800B700AA010E0044019A01A200CB00E4016C0088',
    (0xEE,): '006000FC01110008016501A1016601BD0110',
    (0xEF,): '00020070001B006000EE0007000800DF016C01670108010A',
    (0xF0,): '000200050070006700EE000900B700DF018A00BB00E70074018002320108010A',
    (0xF1,): '00D900B3004500CB00AE010E00D60092016700260182016B021302320108',
    (0xFC,): '00F2012C011B004900E1013201840018014000EB015901B5000D014B016B02440047019000A3',
    (0xFF,): '004400B300CB0109013200E2006101900183016C012900AE01E100430040',
    (0x102,): '011F00FD00AE0017012D00F3004400F600FA002C002601AA0119007C01A301D5007000BD',
    (0x111,): '004900850062000D0024018401A1018001B001EC00FB014B02440190',
    (0x116,): '003600EF00610010015A0188011A016A016301E701D5014C013A',
    (0x118,): '003200D4010600C2012001A9006D00E301E5011D024501F6011A0253',
    (0x122,): '00CB00B90010013E0195019001C2020300AF',
    (0x12A,): '00E3002F011F0015014101390022015A01E7014A017F012501C500BB00C300D90030',
    (0x12B,): '00DE00CD0026014F01BE00CB01D501C9',
    (0x12E, 0x3A3,): '006900EC01A10104016C0185010F01BD00D40170011E0103',
    (0x130,): '011B00220017010900AE006701BA019701C9011401BE00B300BD',
    (0x135,): '00F2001D00FD00AE008101B301A701A801A6019F01E6015F01E1025600D1',
    (0x139,): '00E2013E010F00E301950092004502820044016300CF',
    (0x13A,): '00E2013E004A00E3019501BD0139006D013800D50163',
    (0x13B,): '00BF00EB002A00B2004F004B00AA01B5019200CA016B0140014B01B6014602CF',
    (0x13C,): '0097007B00DC00AE00C200BD01B9025701F302B5',
    (0x13E,): '00380026002500F60081016A00C202940160',
    (0x140,): '0026002500AD00D600AE005A0141006F0022018801E701AC01F300CD',
    (0x144,): '011C00CB00D60119005A008201E101F3011400F600AF',
    (0x148,): '00740062001000AF00D2015500CB019E01C20144016C026F',
    (0x14D,): '0061007200E400630129019701800163013000D30247013601B0016E',
    (0x155,): '012C011B002200F6011A011400E8015D017801F2002601C5019F00A3',
    (0x159,): '0070006900F3017A014100AE004800CB01BE0014',
    (0x166, 0x613,): '003200AE005F011100F8006901F4011D0142024200C301F60116',
    (0x167, 0x3AC, 0x614,): '00E200B90026011500AE00D401AC018201850174017E00E001FA00C30247002C016C',
    (0x169,): '014F00BF00CD00320075013701A301FA0139019F022C',
    (0x183,): '0184004A0141002200260148019200250085011400FE010000FF019E01D5024401E401F8',
    (0x186,): '00070009001800E301010074010E00FC012B0044011201F5010800420264019F',
    (0x189,): '01CA00300119012C00BD00AD00AF0061018800380129007500C402840163',
    (0x193,): '01A701A801A60062015000240190015F008100180144010E025601390260',
    (0x196,): '00BF00EB002A00B2004F004B00AA01B50146019200CA016B014002CF',
    (0x1B1,): '003200AE005F011100F8006901F4011D014201F60116',
    (0x1B2,): '00E4002B007B002600F200B801360182007200E701EC01E1024700A3',
    (0x1B7,): '00F8005F006600FC010F006D0166012A016900CC01A101D701DE00C402810141',
    (0x1B8,): '00D9007600D701380044010E0164018301AA016B00CB0045',
    (0x1BA,): '00C200DC006C011E012001A901BD00AB01EC003201F6',
    (0x1BE,): '007A00CC002600AE001200E401AC0044016B01EF00780232005A',
    (0x1BF,): '00EE00C5002C00AA014700880061019A00F20043014E012B01A2010A01FD013500880150',
    (0x1CA,): '00EF003800720015012C00F3015A0096014401D50085016E006D',
    (0x1CB,): '004901590192004A002600360017008201A3016B014B0137',
    (0x1EF,): '01BD016B008900E7015900E600F300E400D400EF024400EB',
    (0x1F5,): '017F00C501930174016A01900178006702150335011A',
    (0x1FA,): '0150001C00BD007A00CC00CB011900E401A801A601A701EF02940157',
    (0x1FD,): '000601EC00B9013900CC00E301190157017F0068006200A3',
    (0x207,): '00D3005F00FD0204011100EA017D019001B0',
    (0x211,): '014E00E5019E0132013F0042008201AF00A3',
    (0x214,): '019900CB0044000400C1010900C501D5018B00B300B7026401B0',
    (0x217,): '0160011F012C01AA00D600AD0036019E01EF025700BD005C',
    (0x21C,): '013E0067000D00AA0061017E00E201250193024400AD019F00EB0184',
    (0x21F,): '0029002A018600BF002401AF002C00D2',
    (0x222,): '016B00E3014101390140010600FB019F018401BD0245010B',
    (0x226, 0x442,): '0081003D0155014A006100FA0063016A011701C9011B',
    (0x227,): '002601AF00E400FD01A801A600FB0074004400D4017E0284019100B4',
    (0x22D,): '00CB014E01900148004400AE00BF014F01D50233011A',
    (0x234,): '0160011A00580015014E00AF00FA0022007501810298014F00CD',
    (0x236,): '00D301B0019601C9011A019E002C01F6019F0068',
    (0x23C,): '00E70027019100BD011A013900D600CB00AF0328',
    (0x23E,): '00F300FD016501BD00D4018F01F900FC0103',
    (0x244,): '00D3016A0010013A0077017E017D012C01C50123011B',
    (0x246,): '0160016B011E01DB014E018901A400B502910099022C',
    (0x24B,): '016300E701360193015F00CC0157014100E20239028601B0',
    (0x24C,): '00E000E40044001E00B901C20067011A0211019000A3',
    (0x24E,): '017C004A004D004E00CD006F00CB00220184',
    (0x250,): '0097006D00DC003600690084003D0277',
    (0x252,): '00DC011F014100F3003600CB0154',
    (0x253,): '002A002801B801AF00E4003200B90125028200680263020A',
    (0x255,): '014B004900BF01840192016401AF01BE01EB011A005C',
    (0x25D,): '00640032013601800181007001A1011D014201F600C200F4',
    (0x262,): '0044007400B300CB000D0190011B00E70196006A026F0191',
    (0x26B,): '00CB00E900E201090043016C017E011A01F60108',
    (0x26D,): '01A801A6013200B900E400E70156012100E8008901850190',
    (0x272,): '001701AF001D0082015500BD01BA00850232021A011B',
    (0x275,): '00D300D4016300B8011A013901EC005C',
    (0x278,): '006700CB01AF00E201A600B9026F00AF02630170020A',
    (0x27C,): '0051006A00C100CB01AC00EA018900470025',
    (0x28A,): '00EB00BB00AE01F500BF006F00CD026400A201D5',
    (0x28D,): '0111005F010101150281017F01DE',
    (0x290,): '020400AA0186012C0125015A02640044020200BF019F',
    (0x295,): '016E012101F501B001E8',
    (0x29D, 0x46D, 0x46E, 0x46F, 0x470,): '017F01BD0125029D011B',
    (0x2A2,): '01FF017E01F501EC01E002840045',
    (0x2A5,): '010F0119011200700141',
    (0x2A7,): '013F01A900C201D5014F',
    (0x2AA,): '0032011101BD011F01A101EF',
    (0x2AE,): '01ED01D70125010400C20181016F0032',
    (0x2B0,): '0141019F010E015A0190001C',
    (0x2B2,): '01860247007200970257020D00EF',
    (0x2B4,): '01C501EE00CB0098010E0191003D',
    (0x2B6,): '006100890125025C0197020D',
    (0x2B8,): '015D01A601A70131018D01A800AE0058',
    (0x2BA,): '0072007000F3018901B3029100580024',
    (0x2BD,): '0061017E01F601EE012C00E201F5016C00EE01B000D4',
    (0x2BE,): '02560157010E016B029D0189',
    (0x2C0,): '009700AE00E70156004400CB02CF',
    (0x2C3,): '019F00A800C7014E0189',
    (0x2C4,): '01200204011E025702640032018501F6',
    (0x2C8,): '00690036007000F30291',
    (0x2CA,): '019F012100C8016E01B00197',
    (0x2D2,): '00AE006D01D2007200E201B00068011A0163',
    (0x2D5,): '01A1002200F200FC011701010284023F',
    (0x2D8,): '00CC00850188025500C301D802CF',
    (0x2DB,): '019D024A0077016E00FD008F01B9',
    (0x2DE,): '0117018301A801A701A6011B',
    (0x2E0,): '006A020F015500CB01B3',
    (0x2E3,): '01D50114011B00850108',
    (0x2E5, 0x491, 0x492, 0x493,): '016D016E00DB01BD00D501B001E3',
    (0x2E6,): '00E2011D028602040249025802340255',
    (0x2E8, 0x494,): '013201A801A601850025011B0183',
    (0x2EA, 0x497,): '014A00360160015A00FA0024',
    (0x2EB,): '00FE010000FF00720263',
    (0x2ED,): '0022002600DE017201AA005A002E01DF011B',
    (0x2F1,): '013700CA013801B001B501840114',
    (0x2F5,): '0232011A001C012100FC00BD',
    (0x2F7,): '00080009018B00CB01D500190295006F00CD0017',
    (0x2F9,): '014000EB0247016C00CC016F011B',
    (0x2FC,): '00CB008501EF017D02180184',
    (0x2FD,): '014601D80281008A01830119',
    (0x2FE,): '004500E901F501BA0062016C0044011A',
    (0x2FF,): '00BF00E801D5006A01C500CD',
    (0x303,): '00CB02570204014100B400F300CF',
    (0x307,): '00CC01110247002F0114',
    (0x308,): '01D5011701C9005300AE00E5',
    (0x30B,): '0160013101A7006300A2',
    (0x30C,): '021E0197000D003602470141',
    (0x30E,): '004400B300E10108',
    (0x32D,): '0088001C018500A20088',
    (0x341,): '0082017C020D01F8',
    (0x34D, 0x4BB, 0x4BC,): '01B0014C0129018801630335',
    (0x358,): '0255026101EF01FF0253',
    (0x3BF,): '008501F20044013200AE00CB00AF01D4022C014D00E8019001A400F3',
    (0x3C1,): '006100CC003200E3014600AF023D0150005F0249018000B40122021D0260002E',
    (0x3C3,): '00F600FB00CB00B90203001D0106013F00E400B3002501D4',
    (0x3C7,): '01DB014F004400AE00CB00AF018901AF006701D500C0',
    (0x3CA,): '017401F300AE011E00D4026400E400B801A900B400FF00FE01000116',
}


def patch_egg_moves(w):
    n = 0
    for species, moves in EGG.items():
        b = bytes.fromhex(moves)
        p = w.raw(b''.join(b[i + 1:i + 2] + b[i:i + 1] for i in range(0, len(b), 2)) + b'\xff\xff')
        for sp in species:
            o = SPECIES_INFO + 0x108 * sp + EGG_PTR
            old = u32(w.r.src, o)
            assert R <= old < R + 0x2000000 or old == 0, hex(sp)
            w.put32(o, R + p, old)
            n += 1
    return n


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
        ('タマゴわざ', patch_egg_moves),
    ]
    out = []
    for name, f in parts:
        out.append('%s %d' % (name, f(w)))
    print('  v105_data: %s（プログラム %d バイト、データ %d バイト）' % ('、'.join(out), r.code - code0, w.data))
    return w.n
