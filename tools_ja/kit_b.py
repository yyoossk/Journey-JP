"""ファイアレッド改良パッチ v1.12.2 の機能を Journey 日本語版に入れる（kit_b）

  build.py から  kit_b.patch(r, enc, alloc_raw, tw)  で呼ぶ。場所は Journey v1.0.4（キットの FR Rev1 の番地は使わない）。
  書きかえる所は、どれも v1.0.4 の英語版（r.src）と いまの中身（r.d）を確かめてから書く。
  確かめの道具：tools_ja/testkit/kit_b/

  #42 かせきを わたした その場で すぐ ふっかつ（グレンじまの けんきゅうじょ）
      Journey の 研究者の スクリプト（0x3BFABD〜）：
        0x3BFB28 specialvar 0x800D, 0x28E（0x818F9B8：かせきを バッグから へらし、0x4069 ＝ 0x8000｜かせき、
                 0x406A ＝ 1 に して 1 を かえす）→ 0 なら 0x3BFB42 へ
        0x3BFB38 loadword「まあまあ！ じかんが かかるんだ…」; callstd 4; release; end（0x406A ＝ 1 の ときも ここへ来る）
        0x406A は マップに 入りなおした ときの スクリプト（0x3BF6EC）で 1 → 2。2 なら 0x3BFB56（0x28F）で うけとる
      直し：0x3BFB38 を  setvar 0x406A, 2 ; goto 0x083BFB56  に して、わたした その場で うけとりの 流れへ
        （まえの セーブで 0x406A ＝ 1 の まま なら、話しかけた ときに すぐ うけとれる）。
      使わなくなった「まあまあ！ じかんが…」の 文（0x3BFE6F、ほかから 指されない）は あきに もどす。

  #44 つりざお（ボロ・いい・すごい）で、つれる 場所なら かならず かかる
      Fishing_CheckForBite（0x816FA38。sFishingStateFuncs 0x871060C の 5 番）：
        つれる ポケモンの いない マップなら「…つれない」（0x816FA4C・0x816FAB8 の 0x82A1FDC）→ そのまま
        0x8180544（せってい。真なら かならず かかる 作り）が 偽の とき：Random() の bit16 で はずれ（0x816FAC6 bmi）
        真の とき：さおごとの かくりつ（25／50／75）の くじ（0x816FB16 bhi）← いまの 作りでは 通らないが 同じく
      直し：はずれへの 分かれ 2 つ（0x816FAC6・0x816FB16）を nop に。ミニゲーム・A を はやく 押したときの にげる は そのまま

  #46 5ばんどうろの そだてやで、どれだけ 育ったかの あとに 今の レベル
      スクリプト 0x3D9E2A：specialvar 0x800D, 0x23B（0x811B32C：GetNumLevelsGainedFromSteps 0x8119788 を
        gStringVar2 に）→ 0 でなければ 0x3D9E66「…レベルが {FD 03} あがったな…」、0 なら 0x3D9E6F「もう きたのか？…」
      直し：0x3D9E66・0x3D9E6F の  loadword ; callstd 4 ; return  を  goto（新しい スクリプト）にして、
        もとの 文 → callnative（今の レベルを gStringVar3 に）→「いまは レベル{FD 04}だ！」→ return
      今の レベル ＝ GetLevelFromBoxMonExp(あずけた ポケモン)（0x81EB830）＋ GetNumLevelsGainedFromSteps（0x8119788）。
        0x8119788 は orig_fixes.py で レベルせいげんを max(せいげん, まえ) で おさえる ように 直した ので、
        ひきとった ときの レベル（せいげん 以上なら そのまま・下なら せいげんまで）と 同じ 数になる。
      2 ひきの そだてや（16ばんどうろ）は レベルが 上がらない（ひきとるとき けいけんちを 足さない）ので さわらない。

  #40 サファリゾーンの のこりの 歩数と ボール：入れない（もう ある・あてはまらない）
      Journey の STARTメニューは サファリの 中で「サファリゾーン ボール：30」を 出す（testkit/kit_b/t_sf_menu.py）。
      Journey の サファリには 歩数の きまりが ない（「ピンポーン！ じかんぎれ」の スクリプト 0x41B0AE を
      どこからも 呼ばない。700 歩 歩いても おわらない：t_sf_steps.py）。のこりの 歩数は 出す ものが ない。
"""
import struct

R = 0x08000000

# ---- #42 かせき
FOSSIL_AT = 0x3BFB38
FOSSIL_OLD = bytes.fromhex('0f00' '6ffe3b08' '0904' '6c' '02')   # loadword 0,0x83BFE6F ; callstd 4 ; release ; end
FOSSIL_TEXT = 0x3BFE6F            # 「まあまあ！ じかんが かかるんだ…」（英語版でも ここ。日本語は その場に 書いてある）
FOSSIL_RECEIVE = 0x3BFB56         # specialvar 0x800D, 0x28F（うけとり）

# ---- #44 つり
FISH_NOP = {0x16FAC6: bytes.fromhex('c5d4'),     # bmi 0x816FA54（Random の bit16 で はずれ）
            0x16FB16: bytes.fromhex('9dd8')}     # bhi 0x816FA54（くじ が かくりつより 上で はずれ）

# ---- #46 そだてや
DC_GROWN = 0x3D9E66               # loadword 0,文 ; callstd 4 ; return（9 バイト）
DC_NOTYET = 0x3D9E6F
DC_MON = 0x3D00                   # gSaveBlock1Ptr->route5DayCareMon（0x811B32C と 同じ）
SAVEBLOCK1_PTR = 0x030054DC
GET_LEVEL_FROM_BOXMON_EXP = 0x081EB830
GET_NUM_LEVELS_GAINED = 0x08119788
CONVERT_INT_TO_DEC = 0x0823FA4C   # ConvertIntToDecimalStringN(dest, value, mode, n)
STRVAR3 = 0x0203BD54              # gStringVar3（{FD 04}。0x84BA574 の 表の 3 つめ）
DC_NOW_TEXT = 'いまは レベル{FD 04}だ！'


def _same(r, off, b, src=True):
    """r.d（と src=True なら 英語版 r.src も）が b か"""
    if src:
        assert bytes(r.src[off:off + len(b)]) == b, ('kit_b: 英語版と ちがう', hex(off), bytes(r.src[off:off + len(b)]).hex(), b.hex())
    assert bytes(r.d[off:off + len(b)]) == b, ('kit_b: いまの 中身が ちがう', hex(off), bytes(r.d[off:off + len(b)]).hex(), b.hex())


def _refs(d, target):
    p = struct.pack('<I', R + target)
    out, j = [], d.find(p)
    while j >= 0:
        out.append(j)
        j = d.find(p, j + 1)
    return out


def fossil(r, tw):
    _same(r, FOSSIL_AT, FOSSIL_OLD)
    # まわり：0x28E の あと 0 なら 0x3BFB42、0x406A＝1 でも ここ、うけとりは 0x3BFB56
    _same(r, 0x3BFB28, bytes.fromhex('26 0d80 8e02  21 0d80 0000  06 01 42fb3b08'.replace(' ', '')))
    _same(r, 0x3BFACA, bytes.fromhex('21 6a40 0100  06 01 38fb3b08'.replace(' ', '')))
    _same(r, FOSSIL_RECEIVE, bytes.fromhex('26 0d80 8f02'.replace(' ', '')))
    new = struct.pack('<BHH', 0x16, 0x406A, 2) + struct.pack('<BI', 0x05, R + FOSSIL_RECEIVE)
    assert len(new) == len(FOSSIL_OLD)
    r.put(FOSSIL_AT, new, FOSSIL_OLD)
    # 使わなくなった 文を あきに（ほかから 指されていない ことを 確かめる）
    assert _refs(r.src, FOSSIL_TEXT) == [FOSSIL_AT + 2], [hex(x) for x in _refs(r.src, FOSSIL_TEXT)]
    assert _refs(r.d, FOSSIL_TEXT) == [], [hex(x) for x in _refs(r.d, FOSSIL_TEXT)]
    e = r.d.find(b'\xff', FOSSIL_TEXT, FOSSIL_TEXT + 200)
    assert 0 < e - FOSSIL_TEXT < 60 and not tw.free.inside(FOSSIL_TEXT, e + 1)
    tw.free.add(FOSSIL_TEXT, e + 1)
    return 1


def fishing(r):
    n = 0
    # まわり：はずれの 先（0x816FA54：movs r3,#0xE ; strh r3,[r4,#8]）と、くじの 前後
    _same(r, 0x16FA54, bytes.fromhex('0e232381'))
    _same(r, 0x16FAC0, bytes.fromhex('9ef0cafec003'))     # bl Random ; lsls r0,r0,#15
    _same(r, 0x16FB14, bytes.fromhex('ae42'))             # cmp r6,r5
    for a, old in FISH_NOP.items():
        r.put(a, bytes.fromhex('c046'), old)              # nop（mov r8,r8）
        n += 1
    return n


def daycare(r, enc, alloc_raw, tw):
    # 0x23B の あとの 分かれ（0 でなければ そだった、0 なら まだ）
    _same(r, 0x3D9E2F, bytes.fromhex('26 0d80 3b02  21 0d80 0000  07 05 669e3d08  21 0d80 0000  07 01 6f9e3d08'.replace(' ', '')))
    # 0x23B（0x811B32C）が 0x8119788 を 呼び、あずけた ポケモンは gSaveBlock1Ptr + 0x3D00
    _same(r, 0x11B32C, bytes.fromhex('0f4b30b51d68f423'))
    _same(r, 0x11B33E, bytes.fromhex('fef723fa'))
    _same(r, 0x11B36C, struct.pack('<III', SAVEBLOCK1_PTR, 0x0203BE54, 0x0203BF54))
    _same(r, 0x4BA574, struct.pack('<III', 0x0203BF54, 0x0203BE54, STRVAR3))   # {FD 02}〜{FD 04}

    lv = r.add_code('''
        push {r4, r5, lr}
        ldr r5, =0x%X
        ldr r5, [r5]
        ldr r0, =0x%X
        adds r5, r5, r0
        movs r0, r5
        ldr r3, =0x%X
        bl 9f
        movs r4, r0
        movs r0, r5
        ldr r3, =0x%X
        bl 9f
        adds r1, r4, r0
        ldr r0, =0x%X
        movs r2, #0
        movs r3, #3
        ldr r4, =0x%X
        bl 8f
        pop {r4, r5}
        pop {r0}
        bx r0
9:
        bx r3
8:
        bx r4
        .ltorg
''' % (SAVEBLOCK1_PTR, DC_MON, GET_LEVEL_FROM_BOXMON_EXP + 1, GET_NUM_LEVELS_GAINED + 1, STRVAR3,
       CONVERT_INT_TO_DEC + 1))
    now = tw.alloc(enc(DC_NOW_TEXT))
    n = 0
    for at in (DC_GROWN, DC_NOTYET):
        old = bytes(r.d[at:at + 9])
        assert old[:2] == b'\x0f\x00' and old[6:] == b'\x09\x04\x03', (hex(at), old.hex())
        src_old = bytes(r.src[at:at + 9])
        assert src_old[:2] == b'\x0f\x00' and src_old[6:] == b'\x09\x04\x03', (hex(at), src_old.hex())
        text = struct.unpack_from('<I', old, 2)[0]
        scr = (old[:8]                                                     # loadword 0, もとの 文 ; callstd 4
               + struct.pack('<BI', 0x23, R + lv + 1)                      # callnative（今の レベル → {FD 04}）
               + struct.pack('<BBI', 0x0F, 0, R + now) + b'\x09\x04'      # loadword 0,「いまは レベル…」; callstd 4
               + b'\x03')                                                  # return
        s = alloc_raw(tw, scr)
        # goto（新しい スクリプト）。のこりの 4 バイト（callstd 4 ; return の あたり）は 通らない が、もとのまま
        r.put(at, struct.pack('<BI', 0x05, R + s) + old[5:], old)
        assert text != 0
        n += 1
    return n


def patch(r, enc, alloc_raw, tw):
    n = 0
    n += fossil(r, tw)
    n += fishing(r)
    n += daycare(r, enc, alloc_raw, tw)
    return n
