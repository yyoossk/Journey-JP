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

  2. サバイバル道場（ヤマブキの かくとうどうじょう）：2 かい かって「やめる」と「1れんしょう しました！」
     （英語版 "You won 1 battle in a row!"）と出る（何かい かっても やめると いつも 1）。
     - スクリプト 0x83C156D：special 0x2AF（道場を おえる：てもちを もどし、記録を のこし、
       STR_VAR_1 ＝ かちぬいた 数（道場の 入れ物 0x203C058 の +4））の あと
       compare VAR_RESULT, 1 → 1 なら「1れんしょう」（0x83C214A。数を 入れない 文）、ちがえば「{STR_VAR_1}れんしょう」。
     - ところが 0x2AF（0x8242351）は VAR_RESULT を 書かない（書くのは VAR_0x8004 ＝ さいこう きろくか、
       VAR_0x8005 ＝ ほうびの かず）。VAR_RESULT には まえの 命令の のこりが 入っている：
       やめた とき → さいごの「ちょうせんを おわりに しますか？」の はい（1）→ いつも「1れんしょう」、
       まけた とき → 0x2AE の まけ（0）→ いつも「{STR_VAR_1}れんしょう」（こちらは 数が あう）。
     直し：0x2AF の さいごの 共通の ところ（0x824236A：VAR_0x8005 を 書き、gStringVar1 に r1 ＝ かちぬいた 数を
       ConvertIntToDecimalString する 前）で VAR_RESULT ＝ かちぬいた 数 も 書く。スクリプトの
       「VAR_RESULT が 1 なら 1 の 文」が もとの つもりどおり「かちぬいた 数が 1 なら」に なる。
       そのあとの スクリプト（0x83C15C4）は special 0x2B0 で VAR_RESULT を 書きなおして から 使うので かわらない。
     ほかの 数の 文（「{STR_VAR_1}せんめ」＝ 0x2AC が かちぬいた 数＋1、「おみごと！ {STR_VAR_1}れんしょう」・
       「{STR_VAR_1}れんしょう！」＝ 0x2AE が 1 ふやした あとの 数、「{STR_VAR_1}れんしょうの ほうび」＝ 0x2B0 が
       25・50・75 の 表から、きろくの 画面（0x2B3）＝ 0x2AF が 書いた さいこう・ぜんかい・かった かいすう）は もとから あう。
       kit_f の バトルタワー・マスタートレーナーは 0x2AF を つかわない（kit_f の おわりの 関数と 自分の 変数で 数える）。
"""

FIX1 = 0x1197D6
FIX1_OLD = bytes.fromhex('e4f72bff0406240ef3e7')
FIX2 = 0x24236A                 # ldr r2,=VAR_0x8005 ; ldr r0,=gStringVar1 ; strh r3,[r2] ; movs r3,#5 ; movs r2,#0
FIX2_OLD = bytes.fromhex('3c4a3c48138005230022')
VAR_RESULT_ADDR, VAR_8005_ADDR, STRVAR1 = 0x02004832, 0x02004840, 0x0203BF54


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

    # ---------------------------------------------------------------- 2. サバイバル道場の「1れんしょう」
    same(0x3C156D, bytes.fromhex('25af02' '210d800100' '060188153c08'))      # special 0x2AF ; compare VAR_RESULT,1 ; goto_if eq
    same(0x24235A, bytes.fromhex('00b59f4216d00022' '3d4b1a8000210023'))      # 0x2AF：ちがう 入れ物 → r1 ＝ 0・r3 ＝ 0
    same(FIX2, FIX2_OLD)
    same(FIX2 + len(FIX2_OLD), bytes.fromhex('fdf76afb'))                     # bl ConvertIntToDecimalString
    same(0x242458, bytes.fromhex('42480002' '40480002' '54bf0302'))         # VAR_0x8004・VAR_0x8005・gStringVar1
    hook = r.add_code('''
        ldr r2, =0x%X
        strh r3, [r2]
        ldr r2, =0x%X
        strh r1, [r2]
        ldr r0, =0x%X
        movs r3, #5
        movs r2, #0
        bx lr
        .pool
    ''' % (VAR_8005_ADDR, VAR_RESULT_ADDR, STRVAR1), near=FIX2)
    r.long_bl(FIX2, hook, FIX2_OLD[:4])
    r.put(FIX2 + 4, bytes.fromhex('c046c046c046'), FIX2_OLD[4:])            # nop ×3（movs r3・r2 は 中で した）
    n += 1
    return n
