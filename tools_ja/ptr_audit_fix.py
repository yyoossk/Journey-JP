"""ポインタの付けかえの点検（英語版と日本語版でちがう 4 バイトのうち、英語版の値が ROM のポインタのもの）で
見つかった、文章でない所の付けかえを英語版にもどす。

  build.py から  ptr_audit_fix.patch(r, enc, alloc_raw, tw)  で呼ぶ（bag_info_fixes の あと、ROM を書き出す前）。

  1. 「Peekaboo!」（0x11A1CD8）のアドレスを、C のコードが データの まとまりの 頭（section anchor）として使っている所
     0x2DEB98・0x2DF568：ldr r3,=0x091A1CD8 ; add r3,r9（または adds r3,r3,r0）; ldrb [r3,#0x14]
                         → 0x11A1CEC からの バイトの表（向き → アニメの番号）を読む
     0x2E0454          ：ldr r6,=0x091A1CD8 ; adds r1,r6,#0x68 → 0x11A1D40 の「 gets a POKéBLOCK?」を つなげる
     文章の付けかえ（textwriter の find_refs は プログラムの定数を すべて 文の始まりとみなす）で
     「いない いない ばあ！」（0x9F920D8）へ 付けかえられ、表の値は 2,0,3,1 → 16,2,8,3（ちがうアニメ）、
     「 gets a …?」の所は 別の文（およがないと いけない）になっていた。
     0x2DDD08（1 字目を命令に書いた「Peekaboo!」のつなげ）は 本当の文なので そのまま。
  2. 音の波形（DirectSound の サンプル）の中で、たまたま 文のアドレスと同じ形だった 4 バイト
     0x1E0CC1C・0x1E13A48（build.py の PTR_TEXT の「Pokémon」）・0x1E18E98（patch_ptr_auto の
     「 as a super sketch model.」）。それぞれ 0x1E0C370・0x1E111D4・0x1E1732C の 波形（音色の表
     0x133B628・0x133B634・0x133C110 から指される）の まん中。
  3. マップの スクリプトの 条件の表（変数 0x4087・値・スクリプト の 8 バイトおき、0x45208C・0x45215B）の中の
     「…08 | 87 40 08」（スクリプトの アドレスの 上の バイト＋変数）が、reach.py が 1 バイトずつ さがして見つけた
     まちがいの文「 a part of my strategy!」（0x408708、文の 途中）のアドレスの形で、そろっていない所
     0x4520C3・0x45219A が 付けかえられ、スクリプトの アドレス 0x084520CE・0x084521A5 が 0x22…… に こわれていた
     （この表を指す マップの スクリプトの 表は どのマップの ヘッダーからも 指されていないので、ふだんは 使われない）。
  4. 地図の 場所の名前（0xEEB144・0xF65A9C）の「Power Plant」が、看板の文と同じ 英語の文なので
     看板の訳「ここは むじん はつでんしょ」になっていた → 場所の名前「むじんはつでんしょ」へ。

英語版と同じ中身か（r.src）を確かめてから書く。ちがうときは書かずに知らせる（skipped）。
"""
import struct

R = 0x08000000

# (ポインタの場所, 英語版の値, わけ)
RESTORE = [
    (0x2DEB98, 0x091A1CD8, 'Peekaboo の表の頭（+0x14 の アニメの表）'),
    (0x2DF568, 0x091A1CD8, 'Peekaboo の表の頭（+0x14 の アニメの表）'),
    (0x2E0454, 0x091A1CD8, 'Peekaboo の表の頭（+0x68 の「 gets a POKéBLOCK?」）'),
    (0x1E0CC1C, 0x0904FFFA, '音の波形 0x1E0C370 の中'),
    (0x1E13A48, 0x0904FFFA, '音の波形 0x1E111D4 の中'),
    (0x1E18E98, 0x090512EB, '音の波形 0x1E1732C の中'),
    (0x4520C3, 0x08408708, 'マップのスクリプトの条件の表（0x45208C）'),
    (0x45219A, 0x08408708, 'マップのスクリプトの条件の表（0x45215B）'),
]

POWER_PLANT_EN = 0x08512E3B
POWER_PLANT_SLOTS = (0xEEB144, 0xF65A9C)


def patch(r, enc, alloc_raw, tw):
    n = 0
    skipped = []
    for slot, en, why in RESTORE:
        if struct.unpack_from('<I', r.src, slot)[0] != en:
            skipped.append((hex(slot), why))
            continue
        if bytes(r.d[slot:slot + 4]) != r.src[slot:slot + 4]:
            r.d[slot:slot + 4] = r.src[slot:slot + 4]
            n += 1
    if all(struct.unpack_from('<I', r.src, s)[0] == POWER_PLANT_EN for s in POWER_PLANT_SLOTS):
        o = tw.alloc(enc('むじんはつでんしょ'))
        for s in POWER_PLANT_SLOTS:
            r.d[s:s + 4] = struct.pack('<I', R + o)
            n += 1
    else:
        skipped.append(('Power Plant', 'ちがう中身'))
    if skipped:
        print('ptr_audit_fix とばした', skipped)
    return n
