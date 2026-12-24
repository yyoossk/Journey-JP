"""もとの Journey（英語版 v1.0.4・v1.0.5 にもある）の不具合の直し。場所は Journey v1.0.4。

  build.py から  orig_fixes.patch(r, enc, alloc_raw, tw)  で呼ぶ。
  書きかえる所は、どれも v1.0.4 の元のバイト（r.src）と いまの中身（r.d）を確かめてから書く。

  1. 5ばんどうろの そだてや（1 ぴき あずける方）：あずけた ポケモンの レベルが レベルせいげんより 上だと
     「レベルが ?1 あがったな」（-35 → 221 を 2 けたで 書いた。上の けたは 字が ないので ?）と出て、
     ひきとる おかねも 22200円（100 ＋ 100×221）のように 大きくなる。
     - 0x8119788 GetNumLevelsGainedFromSteps(daycareMon)：
         まえ = GetLevelFromBoxMonExp(mon)（0x81EB830）、あと = けいけんちに 歩数を 足した レベル、
         あと が レベルせいげん（0x80FE630。せいげんが オフなら 100）を こえたら あと = せいげん、
         あと − まえ を u8 で かえす。→ まえ が せいげんより 上だと マイナス。
       この数を 0x811B33E（「レベルが ◯ あがったな」の gStringVar2）と 0x811B2C6（ねだん（数＋1）×100）が使う。
     - ひきとる ときの 0x81197E0（_TakeMonFromDaycare、5ばんどうろは r1 = 1）：
         レベルが せいげん 以上なら けいけんちを 足さない（レベルは そのまま）。
         せいげんより 下なら けいけんち＝ min(けいけんち＋歩数, せいげんの レベルの けいけんち)。
       → じっさいに ふえる レベルは「まえ が せいげん 以上なら 0、下なら min(あと, せいげん) − まえ」。
     直し：あと を せいげんで おさえる ところで、せいげんの かわりに max(せいげん, まえ) で おさえる
       （まえ ≧ せいげん のとき あと ≧ まえ なので 0 に なり、ひきとった ときの レベルと 文・ねだんが そろう）。
       0x81197D6〜0x81197DF（2 回目の GetLevelCap の 呼び出しと u8 への 切りつめ・b）を
         movs r4,r0（r0 は 0x81197C0 で 読んだ せいげん）; cmp r4,r5 ; bhs 0x81197C8 ; movs r4,r5 ; b 0x81197C8
     2 ひきの そだてや（マップ 59-0）は ひきとるとき けいけんちを 足さない（r1 = 0）作りで、文も ねだんも
     レベルの ふえかたを 見ない（いつも 100円）ので そのまま。
"""

FIX1 = 0x1197D6
FIX1_OLD = bytes.fromhex('e4f72bff0406240ef3e7')


def patch(r, enc=None, alloc_raw=None, tw=None):
    n = 0

    def same(off, b):
        assert bytes(r.src[off:off + len(b)]) == b and bytes(r.d[off:off + len(b)]) == b, \
            ('orig_fixes: 英語版と ちがう', hex(off), bytes(r.d[off:off + len(b)]).hex(), b.hex())

    # ---------------------------------------------------------------- 1. 5ばんどうろの そだてやの レベル・ねだん
    same(0x1197BA, bytes.fromhex('d2f039f80400e4f736ff844206d8601b0006000e15b070bc02bc0847'))
    same(FIX1, FIX1_OLD)
    #   movs r4,r0 ; cmp r4,r5 ; bhs 0x81197C8 ; movs r4,r5 ; b 0x81197C8
    new = bytes.fromhex('0400' 'ac42' 'f5d2' '2c00' 'f3e7')
    assert len(new) == len(FIX1_OLD), new.hex()
    r.put(FIX1, new, FIX1_OLD)
    n += 1
    return n
