# 画面に出るのに英語のまま・ちがう訳のまま残っていた短い文を、表の中のポインタごとに日本語へ付けかえる
#   （1〜2 文字で tw.strings() の取り出しに入らないもの、ほかの文と同じ英語なので辞書の置きかえで
#     別の意味になっていたもの）。build.py の ptr_text のあとに apply(r, tw) を呼ぶ。
#   長い文の訳は tr/manual_v104.txt の「4) どこから出るかを たどって見つけた文」にある。
#   調べ方（どれが本当に出るか）は tools_ja/reach.py の説明を見る。
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from charmap import enc

R = 0x08000000

# (表の場所, 英語, 日本語)。英語版 v1.0.4 でその場所が その英語の文を指していることを確かめてから書く
SLOT_TEXT = [
    # ずかん（HGSS 型）の しんかの じょうけん：「%」のあとに かくりつの数（0x1E2060 の定数）
    (0x1E2060, '%', 'かくりつ '),
    # 戦闘の じょうほうの まど（ランクの へんか など）：かっこは 日本語の字に ないので 「 」にする
    (0x866EC, ')', '」'),
    (0x87B6C, '(', '「'),
    # パソコンの ボックスの メニュー（sMenuTexts。わざ・かくとうの名前と同じ英語なので ちがう訳になっていた）
    (0xFAD870, 'Withdraw', 'つれていく'),     # 「からにこもる」になっていた
    (0xFAD874, 'Move', 'いどう'),             # 「わざ」
    (0xFAD87C, 'Place', 'おく'),              # 「ばしょ」
    (0xFAD89C, 'Give', 'もたせる'),           # 「あげる」
    (0xFAD8A0, 'Give', 'もたせる'),
    # かべがみの えらぶ メニュー（タイプの かべがみ）
    (0xFAD8B0, 'Default', 'きほん'),
    (0xFAD8B4, 'Normal', 'ノーマル'),         # 「ふつう」
    (0xFAD8C8, 'Rock', 'いわ'),               # 「がんせき」
    (0xFAD8D8, 'Fire', 'ほのお'),             # 「ファイア」
    (0xFAD8E4, 'Electric', 'でんき'),         # 「でんげき」
    (0xFAD8E8, 'Psychic', 'エスパー'),        # 「サイコキネシス」
    (0xFAD8F4, 'Dark', 'あく'),               # 「ダーク」
    (0xFAD8F8, 'Fairy', 'フェアリー'),        # 「ようせい」
]


def apply(r, tw):
    n = 0
    for slot, en, jp in SLOT_TEXT:
        v0 = struct.unpack_from('<I', r.src, slot)[0] - R
        assert slot % 4 == 0 and bytes(r.src[v0:v0 + len(enc(en)) + 1]) == enc(en) + b'\xff', ('reach_fixes', hex(slot), en)
        r.put(slot, struct.pack('<I', R + tw.alloc(enc(jp))))
        n += 1
    return n
