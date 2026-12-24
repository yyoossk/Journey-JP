"""v1.0.5 の機能と不具合の直しのうち、プログラムを足すもの（v105_code）を v1.0.4 の日本語版に足す。

  build.py から  v105_code.patch(r, enc, alloc_raw, tw)  で呼ぶ（ptr_audit_fix の前）。
  v1.0.5（roms/journey_v105.gba）の逆アセンブルを読んで、同じ動きを v1.0.4 のプログラムにフックして足す。
  書きかえる所は、どれも v1.0.4 の元のバイト（r.src）を確かめてから書く。
  新しい文の訳は tr/manual_v105_code.txt（「@@ 英語」の次の行が日本語）。

  場所の名前（v1.0.4）
    JRN      0x03000AD8 … Journey の設定の入れ物（セーブされる）へのポインタ。+4 'JRN1'・+8 版（1）・+0xC〜 新しいゲームの設定の値
             +0x634 'JRX2'・+0x638〜0x63A 追加の設定（v1.0.5 は +0x639 の bit6-7 に なつきど、+0x63A の bit0 に きせきで しんかどめ）
    SB1/SB2  0x030054DC / 0x030054D8
    新しいゲームの せってい：ページの表 0x944570（16 バイト × 5）、項目 20 バイト {id, 名前, 値の名前の表, 説明の表, 数・はじめの値}
             値は 0x0200A7A8+0x1E+id に入り、決めると 0x0200A4FC へ写され、0x193F8C で JRN の入れ物へ書かれる
    ゲーム中の せってい：ページの表 0x983F34（12 バイト × 3）、項目 16 バイト {id, 名前, 値の名前, 説明}
             GetOption 0x1801F0・SetOption 0x18036C・数 0x18033C（id 0〜0x22。数の表 0x7ACF38+0x24）
"""
import os, struct

R = 0x08000000
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')

JRN = 0x03000AD8
SB1 = 0x030054DC
SB2 = 0x030054D8

# 関数（v1.0.4）
GET_OPTION = 0x1801F0
SET_OPTION = 0x18036C
FLAG_GET = 0x1391F0
UMOD = 0x0005BC                  # r0 % r1
INC_GAME_STAT = 0x1C7004
TRY_SAVING_DATA = 0x220F0C       # TrySavingData(saveType)
SCRIPT_SETUP = 0x22711C          # ScriptContext_SetupScript(script)

USED = {'code': 0, 'data': 0}
DONE = []


# ------------------------------------------------------------------ 道具
def _tr():
    if not hasattr(_tr, 'd'):
        lines = open(os.path.join(ROOT, 'tr', 'manual_v105_code.txt'), encoding='utf-8').read().split('\n')
        _tr.d = {l[3:]: lines[i + 1] for i, l in enumerate(lines) if l.startswith('@@ ')}
    return _tr.d


def text(tw, enc, en):
    """新しい文（英語 en の訳）をデータのあき領域に置いて、ROM オフセットを返す"""
    j = _tr()[en.replace('\n', '\\n')]
    b = enc(j)
    o = tw.alloc(b)
    USED['data'] += len(b) + 1
    return o


def data(alloc_raw, tw, b):
    o = alloc_raw(tw, b)
    USED['data'] += len(b)
    return o


def code(r, src):
    from asm import assemble
    USED['code'] += len(assemble(src, 0x1FF0400))
    return r.add_code(src)


def hook(r, off, expect, src):
    """r.hook と同じ（RET は off+8）。大きさを数える"""
    f = code(r, src.replace('RET', '0x%X' % (R + off + 8 + 1)))
    jump(r, off, expect, f)


def jump(r, off, expect, target, reg='r3'):
    """off（4 の倍数）の 8 バイト（expect）を「ldr reg,[pc,#0]; bx reg; .word target」にする"""
    assert off % 4 == 0 and len(expect) == 8
    rn = int(reg[1:])
    b = struct.pack('<HHI', 0x4800 | (rn << 8), 0x4700 | (rn << 3), R + target + 1)
    r.put(off, b, expect)


def ptr(r, off):
    return struct.unpack_from('<I', r.d, off)[0]


def put_ptr(r, off, val, expect):
    r.put(off, struct.pack('<I', val), struct.pack('<I', expect))


# ------------------------------------------------------------------ 1. せっていの項目
SETUP_PAGES = 0x944570
FEATURES = 0x9449CC              # 「きのう」ページの項目（11 こ。最後は「つぎ」id 0x4B）
SHINY_VALS = 0x944ECC            # 1/4096 … 1/256
SHINY_DESCS = 0x944D44
MULT_VALS = 0x944EA4             # x1 x2 x4 x8 ひらく（タマゴ ふか）
OFFON_VALS = 0x944EE8            # オフ オン
# 新しい項目の id（新しいゲームの せっていの 値の入れ物の中で、使われていない番号。
# 0x0F・0x10・0x21 は JRN の入れ物に写したあと 0 にされる所で、ほかに読む所がない）
ID_FRIEND, ID_EVIO, ID_AUTOSAVE = 0x0F, 0x10, 0x21
OPT_AUTOSAVE = 0x1B              # ゲーム中の せっていの id。v1.0.5 は 0x23 だが、v1.0.4 の せっていの画面は id 0〜0x22 の
                                 # 0x23 こ分の入れ物しかないので、どこからも使われていない 0x1B を使う（数 3 → 4）
INGAME_PAGES = 0x983F34
OPT_TABLE = 0x7ACF38             # はじめの値 0x24 こ、数 0x24 こ


def patch_options(r, enc, alloc_raw, tw):
    n = 0
    # --- 値の名前・説明の表
    shiny_v = [ptr(r, SHINY_VALS + 4 * i) for i in range(5)] + [R + text(tw, enc, '1/128'), R + text(tw, enc, '1/8')]
    shiny_d = [ptr(r, SHINY_DESCS + 4 * i) for i in range(5)] + \
              [R + text(tw, enc, 'A shiny rate of 1 in 128.'), R + text(tw, enc, 'A shiny rate of 1 in 8.')]
    sv = data(alloc_raw, tw, struct.pack('<7I', *shiny_v))
    sd = data(alloc_raw, tw, struct.pack('<7I', *shiny_d))
    fr_d = data(alloc_raw, tw, struct.pack('<4I', *[R + text(tw, enc, s) for s in (
        'Normal Pokémon friendship gain\nrate.', 'Pokémon gain friendship twice as\nfast.',
        'Pokémon gain friendship 4x\nfaster.', 'Pokémon gain friendship 8x\nfaster.')]))
    ev_d = data(alloc_raw, tw, struct.pack('<2I', *[R + text(tw, enc, s) for s in (
        'Eviolite only boosts defenses;\nPokémon still evolve normally.',
        'Eviolite also prevents evolution\nlike an Everstone.')]))
    off = ptr(r, OFFON_VALS)
    as_v = data(alloc_raw, tw, struct.pack('<4I', off, *[R + text(tw, enc, s) for s in ('500 steps', '1000 steps', '2000 steps')]))
    as_d = data(alloc_raw, tw, struct.pack('<4I', *[R + text(tw, enc, s) for s in (
        'Disables automatic saving. Save\nyour progress via the Start menu.',
        'Records your journey automatically\nevery 500 steps.',
        'Records your journey automatically\nevery 1000 steps.',
        'Records your journey automatically\nevery 2000 steps.')]))
    n_friend = R + text(tw, enc, 'Friendship')
    n_evio = R + text(tw, enc, 'Eviolite lock')
    n_auto = R + text(tw, enc, 'Auto-Save')

    # --- 新しいゲームの「きのう」ページ：いろちがい（7 こ）…タマゴ ふか、なつきど、きせきで しんかどめ、オートセーブ、つぎ
    assert struct.unpack_from('<IIIII', r.src, FEATURES) == (0xD, 0x0846CF2C, 0x08944ECC, 0x08944D44, 5)
    old = [bytearray(r.d[FEATURES + 20 * i:FEATURES + 20 * i + 20]) for i in range(11)]
    assert struct.unpack_from('<I', old[9])[0] == 0x48 and struct.unpack_from('<I', old[10])[0] == 0x4B
    struct.pack_into('<II', old[0], 8, R + sv, R + sd)
    struct.pack_into('<I', old[0], 16, 7)
    new = old[:10] + [
        struct.pack('<IIIII', ID_FRIEND, n_friend, R + MULT_VALS, R + fr_d, 4),
        struct.pack('<IIIII', ID_EVIO, n_evio, R + OFFON_VALS, R + ev_d, 2),
        struct.pack('<IIIII', ID_AUTOSAVE, n_auto, R + as_v, R + as_d, 0x104),    # 4 こ、はじめは 500ほ
        old[10]]
    t = data(alloc_raw, tw, b''.join(bytes(x) for x in new))
    put_ptr(r, SETUP_PAGES + 4, R + t, R + FEATURES)
    r.put(SETUP_PAGES + 8, bytes([len(new)]), b'\x0b')
    n += 1

    # --- ゲーム中の「せってい」ページ：わくの いろ の前に オートセーブ（v1.0.5 と同じ並び）
    assert struct.unpack_from('<I', r.src, INGAME_PAGES + 8)[0] == 15
    ent = ptr(r, INGAME_PAGES + 4) - R
    rows = [bytes(r.d[ent + 16 * i:ent + 16 * i + 16]) for i in range(15)]
    assert struct.unpack_from('<I', rows[14])[0] == 0xC and struct.unpack_from('<I', rows[0])[0] == 0
    rows.insert(14, struct.pack('<IIII', OPT_AUTOSAVE, n_auto, R + as_v, R + as_d))
    t = data(alloc_raw, tw, b''.join(rows))
    put_ptr(r, INGAME_PAGES + 4, R + t, R + ent)
    r.put(INGAME_PAGES + 8, struct.pack('<I', 16), struct.pack('<I', 15))
    # 数の表：はじめの値 1（500ほ）・数 4
    r.put(OPT_TABLE + OPT_AUTOSAVE, b'\x01', b'\x01')
    r.put(OPT_TABLE + 0x24 + OPT_AUTOSAVE, b'\x04', b'\x03')
    # GetOption / SetOption：id 0x1B（オートセーブ）は v1.0.5 と同じく フラグ 0x22・0x27（SB1+0x1274 の bit2・bit7）。
    #   bit2 ＝ 値の bit0 の反対、bit7 ＝ 値の bit1（どちらも 0 なら 500ほ。古いセーブも 500ほ になる）
    hook(r, GET_OPTION, bytes.fromhex('10b504002228' '03d8'), '''
        cmp r0, #0x1B
        bne 1f
        ldr r3, =0x%X
        ldr r3, [r3]
        ldr r0, =0x1274
        ldrb r3, [r3, r0]
        lsrs r0, r3, #7
        lsls r0, r0, #1
        lsrs r3, r3, #3
        bcs 2f
        adds r0, #1
    2:
        bx lr
    1:
        push {r4, lr}
        movs r4, r0
        cmp r0, #0x22
        bhi 3f
        ldr r3, =RET
        bx r3
    3:
        ldr r3, =0x%X
        bx r3
        .ltorg
    ''' % (SB1, R + GET_OPTION + 0x10 + 1))
    hook(r, SET_OPTION, bytes.fromhex('f0b504000d002228'), '''
        cmp r0, #0x1B
        bne 1f
        cmp r1, #3
        bhi 9f
        ldr r3, =0x%X
        ldr r3, [r3]
        ldr r0, =0x1274
        adds r3, r3, r0
        ldrb r0, [r3]
        movs r2, #0x84
        bics r0, r2
        lsrs r2, r1, #1
        bcs 2f
        movs r2, #4
        orrs r0, r2
    2:
        lsrs r2, r1, #2
        bcc 3f
        movs r2, #0x80
        orrs r0, r2
    3:
        strb r0, [r3]
    9:
        bx lr
    1:
        push {r4, r5, r6, r7, lr}
        movs r4, r0
        movs r5, r1
        cmp r0, #0x22
        ldr r3, =RET
        bx r3
        .ltorg
    ''' % SB1)
    # SetOption の bit の書き方：r1 の bit0 が 0 なら bit2 を立てる・r1 の bit1 が 1 なら bit7 を立てる
    #   （lsrs r2,r1,#1 で bit0 → C、lsrs r2,r1,#2 で bit1 → C）

    # --- 新しいゲームで決めたとき（0x193F8C の中、JRX2 を書いたあと）に 3 つを書く。
    #   0x194094：movs r3,#0x49 ; ldrb r0,[r5,r3] ; cmp r0,#4 ; bls … （ここを とりかえて、もとの続き 0x19409E へ）
    #   r5 ＝ 写した値（0x0200A4FC）、r7 ＝ &JRN
    hook(r, 0x194094, bytes.fromhex('4923e85c042800d9'), '''
        ldr r1, [r7]
        ldr r2, =0x639
        ldrb r3, [r1, r2]
        movs r0, #0x3F
        ands r3, r0
        movs r0, #%d
        ldrb r0, [r5, r0]
        lsls r0, r0, #30
        lsrs r0, r0, #24
        orrs r3, r0
        strb r3, [r1, r2]
        movs r0, #%d
        ldrb r0, [r5, r0]
        movs r3, #1
        ands r0, r3
        adds r2, #1
        strb r0, [r1, r2]
        movs r1, #%d
        ldrb r1, [r5, r1]
        movs r0, #0x%X
        ldr r3, =0x%X
        bl 8f
        movs r3, #0x49
        ldrb r0, [r5, r3]
        cmp r0, #4
        bls 1f
        movs r0, #2
    1:
        ldr r3, =0x%X
        bx r3
    8:
        bx r3
        .ltorg
    ''' % (ID_FRIEND, ID_EVIO, ID_AUTOSAVE, OPT_AUTOSAVE, R + SET_OPTION + 1, R + 0x19409E + 1))
    # --- NewGameInitData（0x1C0318）は、はじめに ゲーム中の せってい（id 0〜0x22）を とっておき、0x193F8C で
    #   新しいゲームの せっていを書いたあと（0x1C0548〜）に もどす。オートセーブ（0x1B）は もどさない
    #   （新しいゲームの せっていで えらんだ値のまま。v1.0.5 も 0x23 は もどす表の外）
    #   0x1C0548：bl 0x81934BC ; cmp r0,#0 ; beq 0x1C0560
    f = code(r, """
        cmp r4, #0x%X
        beq 1f
        ldr r3, =0x081934BD
        bl 8f
        cmp r0, #0
        beq 2f
        ldr r3, =0x081C0551
        bx r3
    2:
        ldr r3, =0x081C0561
        bx r3
    1:
        ldr r3, =0x081C0569
        bx r3
    8:
        bx r3
        .ltorg
    """ % OPT_AUTOSAVE)
    jump(r, 0x1C0548, bytes.fromhex('d2f7b8ff002807d0'), f)
    n += 1
    return n


# ------------------------------------------------------------------ 2. いろちがいの確率（1/128・1/8 を足す）
#   0x1959B8：いろちがいの しきい値（16 ビットの いろちがいの値 ＜ しきい値）。v1.0.4 は 8,16,32,64,256（1/4096 の
#   つもりが 1/8192、1/512 が 1/1024 …）。v1.0.5（0x1BE250）は 16,32,64,128,256,512,8192 の表になった
def patch_shiny(r):
    f = code(r, '''
        ldr r3, =0x%X
        ldr r3, [r3]
        cmp r3, #0
        beq 9f
        ldr r2, =0x314E524A
        ldr r1, [r3, #4]
        cmp r1, r2
        bne 9f
        ldrb r2, [r3, #8]
        cmp r2, #1
        bne 9f
        ldrb r3, [r3, #0x19]
        cmp r3, #6
        bls 1f
        movs r3, #6
    1:
        lsls r3, r3, #1
        adr r2, 2f
        ldrh r0, [r2, r3]
        bx lr
    9:
        movs r0, #8
        bx lr
        .align 2
    2:
        .short 16, 32, 64, 128, 256, 512, 8192
        .align 2
        .ltorg
    ''' % JRN)
    jump(r, 0x1959B8, bytes.fromhex('0b4b1b68002b11d0'), f)
    return 1


# ------------------------------------------------------------------ 3. なつきどの倍率
#   AdjustFriendship（0x1EBD..）の 0x1EBED8：bl 0x81EBD88（ふえる量） ; add r0,r9 ; cmp r0,#0xff。
#   v1.0.5（0x21E5E2）と同じく、ふえる量が 0 より大きいときだけ「量 << 倍率」にする
def patch_friendship(r):
    f = code(r, '''
        ldr r3, =0x081EBD89
        bl 8f
        cmp r0, #0
        ble 9f
        ldr r3, =0x%X
        ldr r3, [r3]
        cmp r3, #0
        beq 9f
        ldr r1, [r3, #4]
        ldr r2, =0x314E524A
        cmp r1, r2
        bne 9f
        ldr r1, =0x634
        ldr r1, [r3, r1]
        ldr r2, =0x3258524A
        cmp r1, r2
        bne 9f
        ldr r1, =0x639
        ldrb r2, [r3, r1]
        lsrs r2, r2, #6
        lsls r0, r2
    9:
        add r0, r9
        cmp r0, #0xFF
        ldr r3, =0x081EBEE1
        bx r3
    8:
        bx r3
        .ltorg
    ''' % JRN)
    jump(r, 0x1EBED8, bytes.fromhex('fff756ff4844ff28'), f)
    return 1


# ------------------------------------------------------------------ 4. しんかのきせきで しんかどめ
#   GetEvolutionTargetSpecies（0x1EFA78）の 0x1EFB16〜：tst r2,r3 ; beq ; cmp r0,#0x21（かわらずのいし）; beq しない。
#   v1.0.5（0x214668）は 0x57（しんかのきせき）でも せってい（JRX2 +0x63A の bit0）が オンなら同じに止める
def patch_eviolite(r):
    f = code(r, '''
        beq 1f
        cmp r0, #0x21
        beq 7f
        cmp r0, #0x57
        bne 1f
        ldr r3, =0x%X
        ldr r3, [r3]
        cmp r3, #0
        beq 1f
        ldr r0, [r3, #4]
        ldr r2, =0x314E524A
        cmp r0, r2
        bne 1f
        ldr r0, =0x634
        ldr r0, [r3, r0]
        ldr r2, =0x3258524A
        cmp r0, r2
        bne 1f
        ldr r0, =0x63A
        ldrb r0, [r3, r0]
        lsrs r0, r0, #1
        bcs 7f
    1:
        mov r3, r9
        ldr r0, =0x081EFB21
        bx r0
    7:
        ldr r3, =0x081EFAE9
        bx r3
        .ltorg
    ''' % JRN)
    jump(r, 0x1EFB18, bytes.fromhex('01d02128e4d04b46'), f)
    return 1


# ------------------------------------------------------------------ 5. オートセーブ
#   v1.0.5：歩くたびに数え（0x300D9C）、決めた歩数でフィールドの CB2（0x1F0AA4）が「Auto-Saving...」を出して
#   TrySavingData(0) し、「Auto-Saved!」を出す（新しい小さな まどの しくみ）。
#   日本語版：歩いたときの スクリプトを さがす所（0x15434E の bl 0x81539DC）のあとで、ほかに何も始まらなかったら、
#   歩数（GAME_STAT_STEPS）が 500・1000・2000 の倍数のときに スクリプトで まどを出して セーブする。
#   サファリゾーン（フラグ 0x800）・v1.0.5 が よける部屋（レイアウト 0x15F・0x160・0x166・0x167・0x169・0x17A）では しない
def patch_autosave(r, enc, alloc_raw, tw):
    saving = text(tw, enc, 'Auto-Saving...')
    saved = text(tw, enc, 'Auto-Saved!')
    native = code(r, '''
        push {lr}
        movs r0, #0
        ldr r3, =0x%X
        bl 8f
        movs r0, #0
        ldr r3, =0x%X
        bl 8f
        pop {r0}
        bx r0
    8:
        bx r3
        .ltorg
    ''' % (R + INC_GAME_STAT + 1, R + TRY_SAVING_DATA + 1))
    scr = b'\x69' + b'\x67' + struct.pack('<I', R + saving) + b'\x66' + b'\x23' + struct.pack('<I', R + native + 1) + \
          b'\x67' + struct.pack('<I', R + saved) + b'\x66' + b'\x28' + struct.pack('<H', 30) + b'\x68\x6b\x02'
    script = data(alloc_raw, tw, scr)
    f = code(r, '''
        mov r3, r8
        lsrs r1, r3, #0x10
        movs r0, r4
        movs r2, r6
        ldr r3, =0x081539DD
        bl 8f
        cmp r0, #1
        beq 7f
        movs r0, #0x%X
        ldr r3, =0x%X
        bl 8f
        subs r0, #1
        cmp r0, #2
        bhi 6f
        lsls r0, r0, #1
        adr r1, 5f
        ldrh r1, [r1, r0]
        push {r1}
        ldr r0, =0x800
        ldr r3, =0x%X
        bl 8f
        pop {r1}
        cmp r0, #0
        bne 6f
        ldr r3, =0x02005298
        ldrh r3, [r3, #0x12]
        adr r2, 4f
    3:
        ldrh r0, [r2]
        cmp r0, #0
        beq 2f
        adds r2, #2
        cmp r0, r3
        beq 6f
        b 3b
    2:
        ldr r3, =0x%X
        ldr r3, [r3]
        ldr r0, =0x%X
        ldr r0, [r3, r0]
        ldr r3, =0x%X
        ldr r3, [r3]
        ldr r2, =0x%X
        ldr r3, [r3, r2]
        eors r0, r3
        cmp r0, #0
        beq 6f
        ldr r3, =0x%X
        bl 8f
        cmp r0, #0
        bne 6f
        ldr r0, =0x%X
        ldr r3, =0x%X
        bl 8f
        movs r0, #1
        b 7f
    6:
        movs r0, #0
    7:
        cmp r0, #1
        ldr r3, =0x08154355
        bx r3
    8:
        bx r3
        .align 2
    5:
        .short 500, 1000, 2000
        .align 2
    4:
        .short 0x15F, 0x160, 0x166, 0x167, 0x169, 0x17A, 0
        .align 2
        .ltorg
    ''' % (OPT_AUTOSAVE, R + GET_OPTION + 1, R + FLAG_GET + 1, SB2, 0xAC, SB1, 0x1590 + 5 * 4, R + UMOD + 1,
           R + script, R + SCRIPT_SETUP + 1))
    # 0x15434C：lsrs r1,r3,#0x10 ; bl 0x81539DC ; cmp r0,#1 → ここから飛ぶ（r3 は r8 の写しで、このあと使わない）
    jump(r, 0x15434C, bytes.fromhex('190cfff745fb0128'), f)
    return 1


# ------------------------------------------------------------------ 6. てもちの画面で 持ち物を入れかえると まどの色・持ち物のアイコンがおかしくなる
#   てもちの画面の 持ち物のアイコン（3 つ、タグ 0xD75B〜0xD75D）の パレットの番号は 0x251C74 で 1 回だけ AllocSpritePalette して
#   てもちの画面の入れ物 +0x1B〜0x1D に入れ、すでに入っていれば（0xFF でなければ）そのまま使う。
#   バッグから もどって「いれかえますか？」に なるときは、画面の パレットを読みこむ前に とったので 0〜2 になり、
#   そのあと まど（パレット 0、タグ 0xD750）などが同じ番号に入る → まど・アイコンの色がこわれる（英語版 v1.0.4 も同じ）。
#   v1.0.5 は 画面の パレットのあとに とるので 8〜10 になる。日本語版は「入っている番号の タグが 0xD75B でなければ とり直す」にする
def patch_held_item_pal(r):
    f = code(r, """
        push {r4, r5, lr}
        ldr r4, =0x0203C27C
        ldr r3, [r4]
        ldrb r3, [r3, #0x1b]
        cmp r3, #0xF
        bhi 1f
        lsls r3, r3, #1
        ldr r2, =0x03002170
        ldrh r3, [r2, r3]
        ldr r2, =0xD75B
        cmp r3, r2
        bne 1f
        movs r3, #1
        b 2f
    1:
        movs r3, #0
    2:
        cmp r3, r0
        beq 3f
        ldr r3, =0x08251C87
        bx r3
    3:
        ldr r3, =0x08251CB5
        bx r3
        .ltorg
    """)
    jump(r, 0x251C74, bytes.fromhex('30b51c4c2368db7e'), f)
    return 1


# ------------------------------------------------------------------ 7. 赤い画面（assertf）で止まる
#   v1.0.4 は 止まらない たしかめ（AssertF、0x879C）に ひっかかると 赤い画面を出して 待つ（たたかいの AI が とくせいを
#   読むときの 合計 0 など）。v1.0.5 は この たしかめを 全部はずして作られている（「%s:%d: …」の文が 158 → 5 こ。
#   のこったのは 止まる たしかめ 0x87BC の分だけ）。同じく 0x879C を すぐ もどるようにする
def patch_assertf(r):
    r.put(0x879C, b'\x70\x47', b'\x0e\xb4')       # push {r1-r3} → bx lr
    return 1


# ------------------------------------------------------------------ 8. 道具の ランダマイザーで いあいぎりの木から まき（Wood）が出ない
#   道具を ランダムにする所（0x191C00）は 0・0x36A・0x2F3・大事なもの などを よける。v1.0.5（0x1B839C）は
#   まき（0x3BF）も よける（木を切ると まきが出るように）。0x191C48：ldr r3,=0x2F3 ; cmp r11,r3 ; beq ; mov r0,r11
def patch_wood(r):
    f = code(r, """
        ldr r3, =0x2F3
        cmp r11, r3
        beq 1f
        ldr r3, =0x3BF
        cmp r11, r3
        beq 1f
        mov r0, r11
        ldr r3, =0x08191C51
        bx r3
    1:
        ldr r3, =0x08191C1F
        bx r3
        .ltorg
    """)
    jump(r, 0x191C48, bytes.fromhex('434b9b45e7d05846'), f)
    return 1


# ------------------------------------------------------------------ 9. ゴージャスボールで つかまえると こたいちが 3つ 31
#   v1.0.5：「A luxury ball that guarantees 3 max IVs upon capture.」。つかまえたとき 相手の ポケモン（gEnemyParty 0x2036388〜）に
#   ボール（MON_DATA_POKEBALL 0x2F）を書く所で、ゴージャスボール（14）なら こたいち（0x30〜0x35）のうち 31 でないものを
#   ランダムに 31 にして、31 が 3 つになるまで。のうりょくを計算しなおす（0x1EDDF0）。
#   SetMonData（0x1E89D0）の入口：push {r4-r6,lr} ; movs r6,r0 ; movs r5,r1 ; sub sp,#4
def patch_luxury(r, enc, tw):
    f = code(r, """
        cmp r1, #0x2F
        bne 9f
        ldrb r3, [r2]
        cmp r3, #14
        bne 9f
        ldr r3, =0x02036388
        cmp r0, r3
        blo 9f
        adds r3, #0xFF
        adds r3, #0xFF
        adds r3, #0xFF
        adds r3, #0x2D
        cmp r0, r3
        bhs 9f
        push {r4, r5, r6, r7, lr}
        sub sp, #4
        movs r4, r0
        bl 9f
        movs r6, #0
        movs r5, #0x30
    1:
        movs r0, r4
        movs r1, r5
        ldr r3, =0x081EA965
        bl 8f
        cmp r0, #31
        bne 2f
        adds r6, #1
    2:
        adds r5, #1
        cmp r5, #0x36
        bne 1b
        movs r7, #0
    3:
        cmp r6, #3
        bhs 5f
        adds r7, #1
        cmp r7, #100
        bhs 5f
        ldr r3, =0x0820E859
        bl 8f
        lsrs r0, r0, #16
        movs r1, #6
        ldr r3, =0x080005BD
        bl 8f
        adds r0, #0x30
        movs r5, r0
        movs r1, r0
        movs r0, r4
        ldr r3, =0x081EA965
        bl 8f
        cmp r0, #31
        beq 3b
        movs r0, #31
        str r0, [sp]
        movs r0, r4
        movs r1, r5
        mov r2, sp
        bl 9f
        adds r6, #1
        b 3b
    5:
        movs r0, r4
        ldr r3, =0x081EDDF1
        bl 8f
        add sp, #4
        pop {r4, r5, r6, r7}
        pop {r0}
        bx r0
    8:
        bx r3
    9:
        push {r4, r5, r6, lr}
        movs r6, r0
        movs r5, r1
        sub sp, #4
        ldr r3, =0x081E89D9
        bx r3
        .ltorg
    """)
    jump(r, 0x1E89D0, bytes.fromhex('70b506000d0081b0'), f)
    # 説明の文
    assert struct.unpack_from('<I', r.src, 0x8C87D0)[0] == 0x0845D91F
    r.put(0x8C87D0, struct.pack('<I', R + text(tw, enc, 'A luxury ball that\nguarantees 3 max\nIVs upon capture.')))
    return 1


# ------------------------------------------------------------------ 10. 野生のレベル合わせを 決まった場所のポケモン・化石にも
#   setwildbattle（0x229EE0）は 伝説（0x1958F8：フリーザー・サンダー・ファイヤー・ミュウツー・ミュウ）とラプラスだけ
#   レベル合わせ（0x2A1E40。せっていが「ふつう」なら もとのレベルを返す）をする。v1.0.5（0x25855C）は せっていが
#   入っていれば どのポケモンでも合わせる → 0x229EFA の bne を b にする（合わせる関数が せっていを見るので同じ）
#   化石（0x18FA3C などの 0x1945D4）：v1.0.4 は てもちの いちばん高いレベル（上限つき）。v1.0.5（0x1BDAA0）は
#   野生のレベル合わせ（ゲーム中の せってい id 0x21）が入っていれば、いちばん高いレベルを もとに合わせたレベル（上限つき）
def patch_scaling(r):
    r.put(0x229EFA, b'\x35\xe0', b'\x35\xd1')
    f = code(r, """
        push {r4, lr}
        movs r0, #0x21
        ldr r3, =0x%X
        bl 8f
        cmp r0, #0
        beq 1f
        ldr r3, =0x0817C06D
        bl 8f
        cmp r0, #0
        ble 1f
        movs r1, #0xFF
        ands r1, r0
        movs r0, #0
        ldr r3, =0x082A1E41
        bl 8f
        movs r4, r0
        ldr r3, =0x08194539
        bl 8f
        cmp r0, r4
        bls 2f
        movs r0, r4
    2:
        pop {r4}
        pop {r1}
        bx r1
    1:
        ldr r3, =0x0817C06D
        bl 8f
        movs r4, #5
        ldr r3, =0x081945DD
        bx r3
    8:
        bx r3
        .ltorg
    """ % (R + GET_OPTION + 1))
    jump(r, 0x1945D4, bytes.fromhex('10b5e7f749fd0524'), f)
    return 1


def patch(r, enc, alloc_raw, tw):
    n = 0
    n += patch_options(r, enc, alloc_raw, tw)
    n += patch_shiny(r)
    n += patch_friendship(r)
    n += patch_eviolite(r)
    n += patch_autosave(r, enc, alloc_raw, tw)
    n += patch_held_item_pal(r)
    n += patch_assertf(r)
    n += patch_wood(r)
    n += patch_luxury(r, enc, tw)
    n += patch_scaling(r)
    print('  v105_code: プログラム %d バイト、データ %d バイト' % (USED['code'], USED['data']))
    return n
