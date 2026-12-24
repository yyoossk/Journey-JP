"""v1.0.5 の たたかいの直し・機能（v105_battle）を v1.0.4 の日本語版に足す。

  build.py から  v105_battle.patch(r, enc, alloc_raw, tw)  で呼ぶ（v105_code のすぐあと）。
  書きかえる所は、どれも v1.0.4 の元のバイト（r.src）を確かめてから書く。

  1. きずなへんげ（サトシゲッコウガ）
  2. カモモンズ（新しいゲームの せってい）
  3. Stat Editor の画面の見出し
"""
import os, struct

R = 0x08000000
USED = {'code': 0, 'data': 0}
SB1 = 0x030054DC
OFFON_VALS = 0x944EE8            # オフ オン
RULES_CATS_LIT = 0x197AEC        # 新しいゲームの せっていの ページの表（0x944570）を指す定数

# 新しい文（英語 → 日本語）
T = {
    'Camomons': 'カモモンズ',
    'Pokémon keep their normal types.': 'ポケモンは もとの タイプの まま',
    'Every Pokémon’s types become\\nthe types of its first two moves.': 'ポケモンの タイプが さいしょの\\nわざ ２つの タイプに なる',
    # Stat Editor
    'Stat': 'じっすう',
    'EVs': 'どりょく',
    'EVs(L)': 'ロック',            # どりょくちロック中（「どりょくL」は となりと重なる）
    'IVs': 'こたい',
    'Party': 'てもち',
    'Box': 'ボックス',
    'Nature': 'せいかく',
    'Stat (edit)': 'のうりょく',
    'HP Type': 'めざパ',
    'Save': 'けってい',
}


def put(r, off, new, old):
    """v1.0.4 の元のバイト（r.src）と いまのバイトが old であることを確かめて書く"""
    assert bytes(r.src[off:off + len(old)]) == old, '%07X: %s' % (off, r.src[off:off + len(old)].hex())
    r.put(off, new, old)


def code(r, src):
    from asm import assemble
    USED['code'] += len(assemble(src, 0x1FF0400))
    return r.add_code(src)


def jump(r, off, expect, target, reg='r3'):
    """off（4 の倍数）の 8 バイト（expect）を「ldr reg,[pc,#0]; bx reg; .word target」にする"""
    assert off % 4 == 0 and len(expect) == 8
    rn = int(reg[1:])
    put(r, off, struct.pack('<HHI', 0x4800 | (rn << 8), 0x4700 | (rn << 3), R + target + 1), expect)


# ------------------------------------------------------------------ 1. きずなへんげ
#   AbilityBattleEffects の ABILITY_BATTLE_BOND（わざのあと、こうげきがわ）：0x80E78F0 で 種族が
#   SPECIES_GRENINJA_BATTLE_BOND（0x458）かを見たあと、0x80E78FC で GetConfig(0xB0 = B_BATTLE_BOND, 既定 8 = GEN_9) を
#   よび、7（GEN_8）より大きいと 0x80E8BCC（第9世代の こうげき・とくこう・すばやさ を あげる だけ）へ行く。
#   GetConfig（0x81959F0）は 0x9F 以外は 既定の値を返すので、v1.0.4 は いつも 第9世代の動きで すがたが かわらない。
#   v1.0.5（0x80F4AD6〜）は この たしかめが なく、いつも サトシゲッコウガ（0x459）に なる
#   （スクリプト BattleScript_BattleBondActivatesOnMoveEndAttacker と「〜は サトシゲッコウガに なった！」は v1.0.4 にも ある）。
#   → 0x80E7902 の bls を b にする
def patch_battle_bond(r):
    put(r, 0x0E7900, bytes.fromhex('0728' '01e0'), bytes.fromhex('0728' '01d9'))
    return 1


# ------------------------------------------------------------------ 2. カモモンズ
#   v1.0.4 にも カモモンズ（タイプが わざの 1・2 番目の タイプに なる）の処理がある（0x8240BBC。たたかう ポケモンの
#   入れ物 r0 を うけとる。SwitchIn・たたかいの はじめ・へんしん などの 4 か所から よばれる）。ただし
#   バトルドージョーの カモモンズバトル（0x0203C058 が 'VS'(0x5356) で +3 が 0 でなく +2 が 3）のときだけ。
#   v1.0.5（0x827344C）は 新しいゲームの せってい「Camomons」（id 0x4D、フラグ 0x4EF = SB1+0x130D の bit7）が
#   入っていても する（ドージョーの ほかの ルールの たたかいでは しない）。
#   日本語版：0x8240BBC（入口）で 判定を足す。せっていの値は 0x0200A7A8+0x1E+0x4D に入るので、
#   0x8193F6C（値を 0x0200A4FC へ写す）で とっておき（CAMO_STASH）、0x8193F8C（新しいゲームの はじめ）で フラグに書く。
#   新しいゲームの「チャレンジ」ページの「さかさバトル」の あと（ぼうけんを はじめる の前）に足す
#   （v105_ui が このあと「さかさしんか」を その うしろに足すので、v1.0.5 と同じ並びになる）
CAMO_ID = 0x4D
CAMO_FLAG_OFF, CAMO_FLAG_BIT = 0x130D, 0x80     # フラグ 0x4EF
CAMO_STASH = 0x0203FFF2          # EWRAM の使っていない所（v105_ui の 0x0203FFF0・0x0203FFF1 のとなり）
DOJO = 0x0203C058


def patch_camomons(r, enc, alloc_raw, tw):
    assert struct.unpack_from('<I', r.src, 0x240C58)[0] == DOJO
    # 入口（0x8240BBC：push {r4-r7,lr} ; ldr r3,=DOJO ; ldr r2,=0x5356 ; ldrh r1,[r3]）を とりかえる。
    #   フラグが立っていて、ドージョーの ほかの ルール（'VS' で +3 が 0 でなく +2 が 3 でない）でなければ、
    #   もとの 0x8240BE2（r4 = r0、r5 = lr、sp-4 の あと）へ。そうでなければ r1〜r3 を もとと同じにして 0x8240BC4 へ
    #   （ドージョーの カモモンズバトルは もとの判定のまま）。
    #   ※ 0x8240BC8〜0x8240BCF は 4 か所から 0x8240BCE（add sp,#4）へ とんでくるので さわらない
    f = code(r, '''
        push {r4, r5, r6, r7, lr}
        ldr r3, =0x%X
        ldr r2, =0x5356
        ldrh r1, [r3]
        ldr r4, =0x%X
        ldr r4, [r4]
        ldr r5, =0x%X
        ldrb r4, [r4, r5]
        movs r5, #0x%X
        tst r4, r5
        beq 8f
        cmp r1, r2
        bne 7f
        ldrb r4, [r3, #3]
        cmp r4, #0
        beq 7f
        ldrb r4, [r3, #2]
        cmp r4, #3
        beq 7f
    8:
        ldr r4, =0x08240BC5
        bx r4
    7:
        mov r5, lr
        movs r4, r0
        sub sp, #4
        ldr r3, =0x08240BE3
        bx r3
        .ltorg
    ''' % (DOJO, SB1, CAMO_FLAG_OFF, CAMO_FLAG_BIT))
    jump(r, 0x240BBC, bytes.fromhex('f0b5264b' '264a1988'), f)

    # 値を写す所（0x8193F6C、r0 = 0x0200A7A8+0x1E）で とっておく
    f = code(r, '''
        movs r1, #0x%X
        ldrb r1, [r0, r1]
        movs r2, #0x80
        orrs r1, r2
        ldr r2, =0x%X
        strb r1, [r2]
        push {r4, lr}
        ldr r4, =0x0200A4FC
        movs r1, r0
        movs r2, #0x4B
        ldr r3, =0x08193F75
        bx r3
        .ltorg
    ''' % (CAMO_ID, CAMO_STASH))
    jump(r, 0x193F6C, bytes.fromhex('10b5064c' '01004b22'), f)

    # 新しいゲームの はじめ（0x8193F8C の おわりの方 0x81940B4。r6 = 0、r3 = 0x4B、r2 は このあと読みなおす）
    f = code(r, '''
        strb r6, [r5, r3]
        subs r3, #0x4A
        strb r3, [r4, #0x18]
        push {r0, r1, r3}
        ldr r0, =0x%X
        ldrb r1, [r0]
        movs r2, #0
        strb r2, [r0]
        cmp r1, #0x80
        blo 1f
        ldr r0, =0x%X
        ldr r0, [r0]
        ldr r2, =0x%X
        adds r0, r0, r2
        ldrb r2, [r0]
        movs r3, #0x%X
        bics r2, r3
        lsls r1, r1, #31
        lsrs r1, r1, #24
        orrs r2, r1
        strb r2, [r0]
    1:
        pop {r0, r1, r3}
        ldr r2, =0x081940BD
        mov r12, r2
        ldr r2, [r7]
        bx r12
        .ltorg
    ''' % (CAMO_STASH, SB1, CAMO_FLAG_OFF, CAMO_FLAG_BIT))
    jump(r, 0x1940B4, bytes.fromhex('ee544a3b' '23763a68'), f, reg='r2')

    # 「チャレンジ」ページに足す
    cats = struct.unpack_from('<I', r.d, RULES_CATS_LIT)[0] - R
    c4 = cats + 16 * 4
    opts, cnt = struct.unpack_from('<IB', r.d, c4 + 4)
    items = [bytes(r.d[opts - R + 20 * i:opts - R + 20 * i + 20]) for i in range(cnt)]
    ids = [struct.unpack_from('<I', it)[0] for it in items]
    assert ids[-1] == 0x4B and 0x3E in ids and CAMO_ID not in ids, ids
    def t(en):
        b = enc(T[en])
        USED['data'] += len(b) + 1
        return R + tw.alloc(b)
    descs = alloc_raw(tw, struct.pack('<II', t('Pokémon keep their normal types.'),
                                      t('Every Pokémon’s types become\\nthe types of its first two moves.')))
    USED['data'] += 8
    new = struct.pack('<IIIII', CAMO_ID, t('Camomons'), R + OFFON_VALS, R + descs, 2)
    lst = alloc_raw(tw, b''.join(items[:-1]) + new + items[-1])
    USED['data'] += 20 * (cnt + 1)
    r.put(c4 + 4, struct.pack('<I', R + lst), struct.pack('<I', opts))
    r.put(c4 + 8, bytes([cnt + 1]), bytes([cnt]))
    return 1


# ------------------------------------------------------------------ 3. Stat Editor の画面の見出し
#   てもちの「ステへんこう」の画面（0x823D8xx〜0x823F4xx）の見出しの文は .rodata の中（0xFA0710〜0xFA0A1C）にあり、
#   プログラムが「頭（0x8FA06C0・0x8FA0740・0x8FA09C0）＋ずらし」で読む（ポインタで指されていない）。
#   文の所は 英語の字の数しか なく（「Stat」→「ステ」）、すぐ うしろは 色の表なので、読む所を あたらしい文に かえる。
#   ・上の列の見出し（窓 1、フォント 0xC：日本語の字が 10 ドットで 3 字しか入らない）は フォント 7（8 ドット）にして、
#     4 字・4 字・3 字が 重ならないように x を 0・36・72 にする（窓の はばは 96）。
#     「EVs(L)」（どりょくちロック中）は「どりょくL」だと となりと重なるので「ロック」（x 40）にする（Stat・EVs／EVs(L)・IVs）
#   ・「Party」「Box」（窓 0）・「Nature」（窓 5）・へんこう中の上の帯の「Stat」「HP Type」「Save」
def patch_stat_editor(r, enc, alloc_raw, tw):
    def t(en):
        b = enc(T[en])
        USED['data'] += len(b) + 1
        return R + tw.alloc(b)

    def bl(at, old, src):
        assert bytes(r.src[at:at + 4]) == old, '%07X' % at
        f = code(r, src)
        r.long_bl(at, f, old)

    # 上の列の見出し：「movs r2,#x ; movs r1,#0xC」（IVs は「movs r2,#0x4C ; movs r0,#1」）を bl にして、
    #   文（sp+0x10）・x・フォント を入れる
    for at, old, en, x, tail in (
            (0x23D92E, '0322' '0c21', 'Stat', 0, ''),
            (0x23D968, '2222' '0c21', 'EVs(L)', 40, ''),
            (0x23DFCE, '2822' '0c21', 'EVs', 36, ''),
            (0x23D992, '4c22' '0120', 'IVs', 72, 'movs r0, #1')):
        bl(at, bytes.fromhex(old), '''
            ldr r2, =0x%X
            str r2, [sp, #0x10]
            movs r2, #%d
            movs r1, #7
            %s
            bx lr
            .ltorg
        ''' % (t(en), x, tail))
    # 「Party」「Box」（r5 = 0x8FA0740 ＋ 0x68・0x64 → sp+0x10）、「Nature」（r3 = 0x8FA0740 ＋ 0x1C → sp+0x10）
    for at, old, en, reg in ((0x23E1F6, '6835' '0495', 'Party', 'r5'), (0x23E258, '6435' '0495', 'Box', 'r5'),
                             (0x23DE08, '1c33' '0493', 'Nature', 'r3')):
        bl(at, bytes.fromhex(old), '''
            ldr %s, =0x%X
            str %s, [sp, #0x10]
            bx lr
            .ltorg
        ''' % (reg, t(en), reg))
    # へんこう中の上の帯：「Save」（r4 = 0x8FA09C0 ＋ 0x58 ; movs r2,#0x61）
    #   「けってい」（7 ドット × 4）を x 0x61 に 書くと 右の 見出し「じっすう」（画面の x 134〜）に くっつくので、
    #   ⒶⒷ の 絵（x 0x4B・0x55）と いっしょに 9 ドット 左へ（ⒶⒷ 0x42・0x4C、文 0x58。英語と 同じく 見出しとの あいだが あく）
    put(r, 0x23F41C, bytes.fromhex('4222'), bytes.fromhex('4b22'))
    put(r, 0x23F42E, bytes.fromhex('4c22'), bytes.fromhex('5522'))
    bl(0x23F448, bytes.fromhex('5834' '6122'), '''
        ldr r4, =0x%X
        movs r2, #0x58
        bx lr
        .ltorg
    ''' % t('Save'))
    # 「Stat」「HP Type」は 定数で指されている
    put(r, 0x23F3EC, struct.pack('<I', t('Stat (edit)')), struct.pack('<I', 0x08FA09D0))
    put(r, 0x23F3FC, struct.pack('<I', t('HP Type')), struct.pack('<I', 0x08FA0988))
    # とくせい・せいかく の 行（窓 4・5、はば 112）：見出し「とくせい」「せいかく」（フォント 0xB）は 英語「Ability」「Nature」
    #   より 6〜7 ドット 長く、えらんだ 行の 左の 矢じるし（スプライト x 0x21、画面の x 31〜34）に かさなる。
    #   ・見出しを x 1 に（とくせい 3→1：画面の x 1〜31、せいかく 2→1：x 1〜29）
    #   ・左の 矢じるしを 5 ドット 右へ（0x21→0x26：x 36〜39）、右の 矢じるしを 3 ドット 右へ（0x6A→0x6D：x 106〜109。
    #     窓の 白い所は x 110 まで）。見出しと 矢じるしの あいだ 4〜6 ドット（英語 6）。矢じるしの あいだは x 40〜105
    #   ・値の まんなかを 矢じるしの あいだの まんなか（x 73 ＝ (112＋0x22)÷2。もとは (112＋0x1C)÷2）に
    #   ・とくせいの名前は 日本語だと 長く（フォント 0xC で 9 字 90 ドット まで）、窓の はば−0x30（64）より 長いと 小さい字
    #     （フォント 0xB、1 字 8 ドット）に なる。64 ドットの 0xC の 名前は 矢じるしに くっつくので、小さい字に する はばを
    #     56 に（0x30→0x38：0xC の 名前は 56 ドットまで → あき 5 ドット 以上）。小さい字で 8 字（64 ドット：フェアリースキン
    #     など 30 こ）は x 41〜104（あき 1）。9 字（72 ドット：スパイシースプレー 1 こ）は 右の 矢じるしに かからない よう
    #     x ≦ 105−はば に よせる（左の 矢じるしには かかる）
    put(r, 0x23DDA0, bytes.fromhex('0122'), bytes.fromhex('0322'))
    put(r, 0x23DE0E, bytes.fromhex('0122'), bytes.fromhex('0222'))
    put(r, 0x23D1CA, bytes.fromhex('2626'), bytes.fromhex('2126'))
    put(r, 0x23D1C8, bytes.fromhex('6d20'), bytes.fromhex('6a20'))
    put(r, 0x23DDB4, bytes.fromhex('3838'), bytes.fromhex('3038'))
    put(r, 0x23DDD0, bytes.fromhex('2232'), bytes.fromhex('1c32'))
    put(r, 0x23DE2C, bytes.fromhex('2232'), bytes.fromhex('1c32'))
    # とくせいの名前の x（0x823DDD2 の GetStringCenterAlignXOffset(フォント, 文, 112＋0x22) の かわり。r4−0x29 ＝ 105）
    f = code(r, '''
        push {r4, lr}
        movs r4, r2
        lsls r0, r0, #24
        lsrs r0, r0, #24
        movs r2, #0
        ldr r3, =0x08275225
        bl 9f
        subs r1, r4, r0
        asrs r1, r1, #1
        subs r4, #0x29
        subs r2, r4, r0
        cmp r1, r2
        ble 1f
        movs r1, r2
    1:
        cmp r1, #0
        bge 2f
        movs r1, #0
    2:
        movs r0, r1
        pop {r4}
        pop {r1}
        bx r1
    9:
        bx r3
        .ltorg
    ''')
    r.long_bl(0x23DDD2, f, bytes.fromhex('48f705f8'))
    return 1


def patch(r, enc, alloc_raw, tw):
    n = 0
    n += patch_battle_bond(r)
    n += patch_camomons(r, enc, alloc_raw, tw)
    n += patch_stat_editor(r, enc, alloc_raw, tw)
    print('  v105_battle: プログラム %d バイト、データ %d バイト' % (USED['code'], USED['data']))
    return n
