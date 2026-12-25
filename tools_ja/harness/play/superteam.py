"""テスト用：てもちを レベル100 の さいきょう チームに書きかえる（ステートを書きかえる）
python3 superteam.py in.ss out.ss
ひでんわざ（いあいぎり・なみのり・かいりき・そらをとぶ・いわくだき・たきのぼり・フラッシュ・ダイビング・ロッククライム）も持たせる"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct
sys.path.insert(0, f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA

ROM = f'{JJP_ROOT}/work/journey_jp.gba'
PARTY = 0x2005564        # gParties[0]（プレイヤー）
COUNT = 0x2000058        # gPartiesCount[0]
SPECIES_INFO = 0xABA62C  # gSpeciesInfo（0x108 バイトずつ、名前は +44）
ORDER = [[0,0,0,0,0,0,1,1,2,3,2,3,1,1,2,3,2,3,1,1,2,3,2,3],
         [1,1,2,3,2,3,0,0,0,0,0,0,2,3,1,1,3,2,2,3,1,1,3,2],
         [2,3,1,1,3,2,2,3,1,1,3,2,0,0,0,0,0,0,3,2,3,2,1,1],
         [3,2,3,2,1,1,3,2,3,2,1,1,3,2,3,2,1,1,0,0,0,0,0,0]]
# (しゅぞく, わざ4つ)
TEAM = [
    (150, [540, 396, 58, 105]),   # ミュウツー：サイコブレイク はどうだん れいとうビーム じこさいせい
    (384, [620, 245, 89, 349]),   # レックウザ：ガリョウテンセイ しんそく じしん りゅうのまい
    (151, [15, 57, 70, 19]),      # ミュウ：いあいぎり なみのり かいりき そらをとぶ
    (249, [249, 127, 148, 291]),  # ルギア：いわくだき たきのぼり フラッシュ ダイビング
    (250, [431, 221, 413, 29]),   # ホウオウ：ロッククライム せいなるほのお ブレイブバード ずつき
    (383, [619, 230, 91, 250]),   # グラードン：だんがいのつるぎ あまいかおり あなをほる うずしお
]

rom = open(ROM, 'rb').read()
g = GBA(ROM)
g.load_state(sys.argv[1])
base = g.read(PARTY, 100)
otid = struct.unpack_from('<I', base, 4)[0]
lang = base[0x12]
otname = base[0x14:0x1B]
ball = None


def make(slot, species, moves):
    pers = 0x10000 * (slot + 1) * 25          # せいかく：がんばりや（%25==0）
    pers -= pers % 24 - 0 if False else 0
    info = SPECIES_INFO + 0x108 * species
    bs = rom[info:info + 6]
    name = rom[info + 44:info + 44 + 13].split(b'\xff')[0][:10]
    sub = [bytearray(12) for _ in range(4)]
    # 0：しゅぞく・けいけんち・なつき
    w0 = species & 0x7FF
    sub[0][0:2] = struct.pack('<H', w0)
    sub[0][2:4] = b'\x00\x00'
    sub[0][4:8] = struct.pack('<I', 2000000)
    sub[0][8] = 0xFF        # ppBonuses
    sub[0][9] = 255         # なつき
    sub[0][10:12] = struct.pack('<H', 4)   # モンスターボール
    # 1：わざ
    for i, m in enumerate(moves):
        sub[1][2 * i:2 * i + 2] = struct.pack('<H', m & 0x7FF)
        sub[1][8 + i] = 40
    # 2：どりょくち
    sub[2][0:6] = bytes([252] * 6)
    # 3：こたいち 31
    sub[3][0] = 0
    sub[3][1] = 0
    sub[3][2:4] = struct.pack('<H', 100)
    iv = sum(31 << (5 * k) for k in range(6))
    sub[3][4:8] = struct.pack('<I', iv)
    raw = bytearray(48)
    for t in range(4):
        pos = ORDER[t][pers % 24]
        raw[12 * pos:12 * pos + 12] = sub[t]
    ck = 0
    for i in range(12):
        v = struct.unpack_from('<I', raw, 4 * i)[0]
        ck += v + (v >> 16)
    ck &= 0xFFFF
    key = pers ^ otid
    enc = bytearray(48)
    for i in range(12):
        v = struct.unpack_from('<I', raw, 4 * i)[0] ^ key
        struct.pack_into('<I', enc, 4 * i, v)
    m = bytearray(100)
    struct.pack_into('<II', m, 0, pers, otid)
    m[8:18] = (name + b'\xff' * 10)[:10]
    m[0x12] = lang
    m[0x13] = 0x02          # hasSpecies
    m[0x14:0x1B] = otname
    struct.pack_into('<HH', m, 0x1C, ck, 0)
    m[0x20:0x50] = enc
    hp = 2 * bs[0] + 204
    st = [2 * b + 99 for b in bs[1:6]]   # こうげき ぼうぎょ すばやさ とくこう とくぼう
    struct.pack_into('<IBBHHHHHHH', m, 0x50, 0, 100, 0xFF, hp, hp, st[0], st[1], st[2], st[3], st[4])
    return bytes(m)


for slot, (sp, mv) in enumerate(TEAM):
    b = make(slot, sp, mv)
    for i, c in enumerate(b):
        g.w8(PARTY + 100 * slot + i, c)
g.w8(COUNT, len(TEAM))
g.run(2)
g.save_state(sys.argv[2])
print('ok', len(TEAM))
