"""ファイアレッド改良パッチ v1.12.2 の機能を Journey 日本語版に入れる（kit_f）

  build.py から  kit_f.patch(r, enc, alloc_raw, tw)  で呼ぶ。場所は Journey v1.0.4（キットの FR Rev1 の番地は使わない）。
  書きかえる所は、どれも v1.0.4 の英語版（r.src）と いまの中身（r.d）を確かめてから書く。
  確かめの道具：tools_ja/testkit/kit_f/

  #48 バトルタワー（クチバの みなとの 船から）
  #49 マスタートレーナー（殿堂入りの あと カントーに 151 人）

  どちらも Journey の サバイバル道場（ヤマブキの かくとうどうじょう）の しくみを つかう（新しく 作らない）。
    道場の 入れ物 DOJO（0x0203C058、0x1AC バイト、セーブされない）：+0 'VS'、+2 たたかいの しゅるい（0 シングル）、
      +3 たたかいちゅう、+4 かちぬいた 数（あいての つよさの 段 は これで きまる）、+6 トレーナー 0x270（にせの トレーナー）、
      +0xA 段、+0xB まけた ときの 文の 番号、+0xC 乱数、+0xF8 にせの struct Trainer（0x34）、+0x12C 3 びきの TrainerMon（0x24 ずつ）、
      +0x198 どりょくち。+0x1AA〜0x1AB は つかわれていない（ここに kit_f の「しゅるい」MODE を おく。道場の 0x2AB・0x2AF が 0 に もどす）
    道場の 特殊命令：0x2A9 でられる 数、0x2AA 3 びき えらぶ、0x2AB はじめる（てもちを セーブ → えらんだ 3 びき だけ → かいふく）、
      0x2AC あいてを つくる、0x2AD たたかう（waitstate。VAR_RESULT ＝ けっか）、0x2AE かったら かいふく・+4 を 1 ふやす（VAR_RESULT 1 ＝ かち）
    道場が うごいている あいだは バッグの どうぐ・にげる・けいけんち・おかね・めのまえが まっくら が ない（Journey の きまり）
    あいての レベルは 0x24212C（道場の あいてを トレーナーの 形に する）で「てもちの いちばん 高い レベル ＋ 段ごとの はば」。
      kit_f は ここに フック：MODE 1 ＝ 50 ちょうど（レベル50クラス）、2 ＝ いちばん 高い レベル（60 より 下なら 60）＋はば（オープンレベル）、
      3 ＝ いちばん 高い レベル ちょうど（マスタートレーナー。てもちは せんとうの 1 ぴき だけ なので その レベル）。
      MODE 3 の ときは あいての かずを 1 ぴきに する（0x2421C8 の partySize 3 → 1）。
"""
import os, struct, json

R = 0x08000000
HERE = os.path.dirname(os.path.abspath(__file__))

USED = {'code': 0, 'data': 0}

# ---- 道場・関数（v1.0.4）
DOJO = 0x0203C058
MODE = DOJO + 0x1AA
SEL_ORDER = 0x0203C2A0           # gSelectedOrderFromParty
PARTY = 0x02036130               # gPlayerParty
VAR_RESULT_ADDR = 0x02004832
VAR_GET = 0x138F94
VAR_SET = 0x139028
FLAG_GET = 0x1391F0
GET_HIGHEST_LV = 0x17C06C        # てもちの（タマゴでない）いちばん 高い レベル
SAVE_PARTY = 0x1A4C30
LOAD_PARTY = 0x1A4C60
PARTY_REFRESH = 0x149E70         # 道場の 0x2AB・0x2AF が LoadPlayerParty の あとに よぶ（つれあるきの こうしん）
MEMSET = 0x1F7C

# ---- スペシャル（Journey v1.0.4 の gSpecials の 番号）
SP_DOJO_COUNT, SP_DOJO_CHOOSE, SP_DOJO_BEGIN = 0x2A9, 0x2AA, 0x2AB
SP_DOJO_MAKE, SP_DOJO_BATTLE, SP_DOJO_RESULT = 0x2AC, 0x2AD, 0x2AE
SP_SEAGALLOP = 0x241             # DoSeagallopFerryScene（VAR_0x8004 ＝ でぱつ、VAR_0x8006 ＝ いきさき）

# ---- フラグ・変数（FRLG の 番号。スクリプトを ぜんぶ たどって だれも さわっていない もの、プログラムの 定数にも ない もの）
FLAG_SYS_GAME_CLEAR = 0x82C
V_STK50, V_STKOP = 0x40C7, 0x40C8        # バトルタワーの いまの れんしょう（レベル50・オープン）
V_BEST50, V_BESTOP = 0x40C9, 0x40CC      # さいこう れんしょう
V_STATE = 0x40BD                         # 0 なし 1 たたかいの へやへ 2 7 にん かちぬいた 3 まけた・やめた 4 たたかいちゅう
V_LV = 0x40BF                            # 0 レベル50 1 オープンレベル
VAR_TEMP_1 = 0x4001
VAR_RESULT = 0x800D

# ---- マップ
BT_GROUP = 31                    # gMapGroups の あいている 群（0〜33 は Journey で NULL）
MAPGROUPS = 0x133C994
TT_LOBBY_HDR = 0x133A22C         # トレーナータワーの ロビー（36-10）の 頭 → バトルタワーの ロビーに 形を かりる
BRUNO_HDR = 0x1339BF0            # シバの へや（35-76）の 頭 → たたかいの へや
VERMILION_HDR = 0x133A830        # クチバシティ（37-5）
MAPSEC_BATTLE_FRONTIER = 0x3A    # 地名「バトルフロンティア」（日本語版の 表に ある）
SEAG_TABLE = 0xF96DFC            # sSeagallopSpawnLocations（4 バイト × 11）
SEAG_TABLE_LIT = 0x22B024
SEAG_CMP = 0x22AFA4              # cmp r3,#10（いきさきの 数 − 1）
SEAG_BT = 11
LOBBY_IN = (9, 13)               # 船で ついた ところ
ROOM_IN = (6, 9)

# ---- 道場の フック
LV_HOOK_AT = 0x2421A2            # ldr r3,[sp,#4] ; mov r12,r3 ; add r0,r12（レベル ＝ 乱数 ＋ いちばん高い＋はばの下）
LV_HOOK_OLD = bytes.fromhex('019b9c466044')
SZ_HOOK_AT = 0x2421C8            # movs r2,#0x18 ; orrs r3,r2（partySize 3）
SZ_HOOK_OLD = bytes.fromhex('18221343')


# ================================================================ 道具
def H(v): return struct.pack('<H', v)
def W(v): return struct.pack('<I', v)
def P(o): return struct.pack('<I', R + o)


def same(r, off, b):
    assert bytes(r.src[off:off + len(b)]) == b, ('kit_f: 英語版と ちがう', hex(off), bytes(r.src[off:off + len(b)]).hex(), b.hex())
    assert bytes(r.d[off:off + len(b)]) == b, ('kit_f: いまの 中身が ちがう', hex(off), bytes(r.d[off:off + len(b)]).hex(), b.hex())


def u16(d, o): return struct.unpack_from('<H', d, o)[0]
def u32(d, o): return struct.unpack_from('<I', d, o)[0]


def code(r, src, near=None):
    from asm import assemble
    USED['code'] += len(assemble(src, 0x1FF0400))
    return r.add_code(src, near=near) if near is not None else r.add_code(src)


def data(alloc_raw, tw, b):
    USED['data'] += len(b)
    return alloc_raw(tw, b)


def text(tw, enc, s):
    b = enc(s)
    USED['data'] += len(b) + 1
    return tw.alloc(b)


class S:
    """スクリプトを 組み立てる（ラベルは 2 回 組んで きめる）"""
    def __init__(self, tw, enc):
        self.tw, self.enc, self.T = tw, enc, {}

    def t(self, s):
        if s not in self.T:
            self.T[s] = text(self.tw, self.enc, s)
        return self.T[s]

    def build(self, alloc_raw, r, fn):
        L = {}
        fn(self, L, 0x1000000, {})
        size = len(self.b)
        o = data(alloc_raw, self.tw, b'\x00' * size)
        fn(self, L, o, L)
        assert len(self.b) == size
        r.put(o, bytes(self.b))
        self.L = {k: o + v for k, v in L.items()}
        return o

    # 下の 命令は self.b に 足す
    def begin(self, base, L):
        self.b = bytearray(); self.base = base; self.L = L; self.L2 = {}
    def lab(self, n):
        self.L[n] = len(self.b)
    def ref(self, n):
        return P(self.base + self.L.get(n, 0))
    def raw(self, b): self.b += b
    def end(self): self.b += b'\x02'
    def ret(self): self.b += b'\x03'
    def call(self, n): self.b += b'\x04' + (self.ref(n) if isinstance(n, str) else P(n))
    def goto(self, n): self.b += b'\x05' + (self.ref(n) if isinstance(n, str) else P(n))
    def goto_if(self, c, n): self.b += b'\x06' + bytes([c]) + (self.ref(n) if isinstance(n, str) else P(n))
    def callstd(self, n): self.b += b'\x09' + bytes([n])
    def setvar(self, v, x): self.b += b'\x16' + H(v) + H(x)
    def addvar(self, v, x): self.b += b'\x17' + H(v) + H(x)
    def copyvar(self, a, b): self.b += b'\x19' + H(a) + H(b)
    def setorcopy(self, a, b): self.b += b'\x1a' + H(a) + H(b)
    def cmp(self, v, x): self.b += b'\x21' + H(v) + H(x)
    def cmpv(self, a, b): self.b += b'\x22' + H(a) + H(b)
    def native(self, fn): self.b += b'\x23' + W(R + fn + 1)
    def special(self, n): self.b += b'\x25' + H(n)
    def waitstate(self): self.b += b'\x27'
    def delay(self, n): self.b += b'\x28' + H(n)
    def setflag(self, f): self.b += b'\x29' + H(f)
    def clearflag(self, f): self.b += b'\x2a' + H(f)
    def checkflag(self, f): self.b += b'\x2b' + H(f)
    def playse(self, n): self.b += b'\x2f' + H(n)
    def fanfare(self, n): self.b += b'\x31' + H(n) + b'\x32'
    def warp(self, g, n, x, y): self.b += b'\x39' + bytes([g, n, 0xFF]) + H(x) + H(y)
    def move(self, lid, m): self.b += b'\x4f' + H(lid) + P(m) + b'\x51' + H(0)
    def lock(self): self.b += b'\x6a\x5a'
    def lockall(self): self.b += b'\x69'
    def release(self): self.b += b'\x6c'
    def releaseall(self): self.b += b'\x6b'
    def closemsg(self): self.b += b'\x68'
    def msg(self, s, std=4):
        self.b += b'\x0f\x00' + P(self.t(s)) + b'\x09' + bytes([std])
    def yesno(self, s): self.msg(s, 5)
    def message(self, s): self.b += b'\x67' + P(self.t(s)) + b'\x66'
    def num(self, i, v): self.b += b'\x83' + bytes([i]) + H(v)
    def species(self, i, v): self.b += b'\x7d' + bytes([i]) + H(v)
    def item(self, i, v): self.b += b'\x80' + bytes([i]) + H(v)
    def random(self, n): self.b += b'\x8f' + H(n)
    def fade(self, k): self.b += b'\x97' + bytes([k])
    def giveitem(self, it, n=1):
        self.b += b'\x1a' + H(0x8000) + H(it) + b'\x1a' + H(0x8001) + H(n) + b'\x09\x00'
    def menu(self, items, cancel_last=True):
        """Journey の dynmultichoice（道場と 同じ 形）。VAR_RESULT ＝ えらんだ 番号（B は 127）"""
        self.b += b'\xe3' + H(0) + H(0) + b'\x00' + b'\x05' + b'\x00' + H(0) + b'\x06' + bytes([len(items)])
        for s in items:
            self.b += P(self.t(s))
    def switch(self, var, cases):
        for v, n in cases:
            self.cmp(var, v); self.goto_if(1, n)
    def ferry(self, frm, to):
        self.setvar(0x8004, frm); self.setvar(0x8006, to)
        self.closemsg(); self.delay(20); self.fade(1); self.special(SP_SEAGALLOP); self.waitstate(); self.end()


def objtmpl(lid, gfx, x, y, mt, script, flag=0, elev=3, rng=0):
    return (bytes([lid]) + H(gfx) + b'\x00' + struct.pack('<hh', x, y) + bytes([elev, mt, rng, 0]) + H(0) + H(0)
            + P(script) + H(flag) + H(0xFFFF))


def bgev(x, y, script, kind=0, elev=0):
    return struct.pack('<hhBBH', x, y, elev, kind, 0) + P(script)


def events(alloc_raw, tw, objs, warps=b'', nw=0, coords=b'', nc=0, bgs=b'', nb=0):
    po = data(alloc_raw, tw, b''.join(objs)) if objs else 0
    pw = data(alloc_raw, tw, warps) if nw else 0
    pc = data(alloc_raw, tw, coords) if nc else 0
    pb = data(alloc_raw, tw, bgs) if nb else 0
    return data(alloc_raw, tw, bytes([len(objs), nw, nc, nb]) + b''.join(W(R + p) if p else W(0) for p in (po, pw, pc, pb)))


def mapscripts(alloc_raw, tw, frame=(), transition=None):
    """ON_FRAME（{変数, 値, スクリプト}）と ON_TRANSITION の 表"""
    t = b''
    if frame:
        ft = data(alloc_raw, tw, b''.join(H(v) + H(x) + P(s) for v, x, s in frame) + H(0))
        t += b'\x02' + P(ft)
    if transition is not None:
        t += b'\x03' + P(transition)
    return data(alloc_raw, tw, t + b'\x00')


# ================================================================ 道場の フック（バトルタワー・マスタートレーナー 共通）
def dojo_hooks(r):
    same(r, LV_HOOK_AT, LV_HOOK_OLD)
    same(r, SZ_HOOK_AT, SZ_HOOK_OLD)
    lv = code(r, '''
        push {r4, r5, lr}
        ldr r1, [sp, #16]
        adds r4, r0, r1
        ldr r5, =0x%X
        ldrb r5, [r5]
        cmp r5, #0
        beq 9f
        cmp r5, #1
        bne 2f
        movs r4, #50
        b 9f
2:      ldr r3, =0x%X
        bl 8f
        cmp r5, #3
        bne 3f
        movs r4, r0
        b 9f
3:      cmp r0, #60
        bge 9f
        movs r1, #60
        subs r1, r1, r0
        adds r4, r4, r1
9:      movs r0, r4
        pop {r4, r5}
        pop {r1}
        bx r1
8:      bx r3
        .pool
    ''' % (MODE, R + GET_HIGHEST_LV + 1), near=LV_HOOK_AT)
    r.long_bl(LV_HOOK_AT, lv, LV_HOOK_OLD[:4])
    r.put(LV_HOOK_AT + 4, b'\xc0\x46', LV_HOOK_OLD[4:])
    sz = code(r, '''
        ldr r2, =0x%X
        ldrb r2, [r2]
        cmp r2, #3
        beq 1f
        movs r2, #0x18
        b 2f
1:      movs r2, #0x08
2:      orrs r3, r2
        bx lr
        .pool
    ''' % MODE, near=SZ_HOOK_AT)
    r.long_bl(SZ_HOOK_AT, sz, SZ_HOOK_OLD)


# 関数を よぶ（r3 を つかう）。ldr r3,=f ; bl 8f … 8: bx r3
def _calls(src, funcs):
    for k, f in funcs.items():
        src = src.replace(k, 'ldr r3, =0x%X\n        bl 8f' % (R + f + 1))
    return src + '\n8:      bx r3\n        .pool\n'


def bt_natives(r):
    N = {}
    # レベル50クラス：えらんだ 3 びきが みな レベル50 いか なら VAR_RESULT ＝ 1
    N['check50'] = code(r, '''
        ldr r3, =0x%X
        movs r2, #0
1:      ldrb r1, [r3, r2]
        cmp r1, #0
        beq 2f
        subs r1, #1
        movs r0, #100
        muls r1, r0
        ldr r0, =0x%X
        adds r0, r0, r1
        adds r0, #0x54
        ldrb r0, [r0]
        cmp r0, #50
        bhi 3f
2:      adds r2, #1
        cmp r2, #3
        bne 1b
        movs r0, #1
        b 4f
3:      movs r0, #0
4:      ldr r3, =0x%X
        strh r0, [r3]
        bx lr
        .pool
    ''' % (SEL_ORDER, PARTY, VAR_RESULT_ADDR))
    # はじめる：MODE ＝ 1（レベル50）か 2（オープン）、道場の かちぬいた 数 ＝ いまの れんしょう（あいての つよさの 段）
    N['begin'] = code(r, _calls('''
        push {r4, lr}
        ldr r0, =0x%X
        CALL_VARGET
        movs r4, r0
        adds r0, #1
        ldr r1, =0x%X
        strb r0, [r1]
        ldr r0, =0x%X
        cmp r4, #0
        beq 1f
        ldr r0, =0x%X
1:      CALL_VARGET
        ldr r1, =0x%X
        strh r0, [r1, #4]
        pop {r4}
        pop {r0}
        bx r0
    ''' % (V_LV, MODE, V_STK50, V_STKOP, DOJO), {'CALL_VARGET': VAR_GET}))
    # おわる：てもちを もとに もどし、道場の 入れ物を 0 に（0x2AF の 記録を のこさない 形）
    N['end'] = code(r, _calls('''
        push {lr}
        CALL_LOAD
        CALL_REFRESH
        ldr r0, =0x%X
        movs r1, #0
        movs r2, #0xD6
        lsls r2, #1
        CALL_MEMSET
        pop {r0}
        bx r0
    ''' % DOJO, {'CALL_LOAD': LOAD_PARTY, 'CALL_REFRESH': PARTY_REFRESH, 'CALL_MEMSET': MEMSET}))
    return N


# ================================================================ #48 バトルタワー
PRIZE_SHORT = list(range(65, 71))                        # HP Up・タウリン・ブロムヘキシン・リゾチウム・キトサン・インドメタシン
PRIZE_LONG = [459, 460, 462, 472, 464, 469, 471, 442]    # ひかりのこな・しろいハーブ・せんせいのツメ・たべのこし・メンタルハーブ・きあいのハチマキ・ピントレンズ・こだわりハチマキ
MV_FACE_UP = bytes([0x01, 0xFE])


def battle_tower(r, enc, alloc_raw, tw):
    N = bt_natives(r)
    sc = S(tw, enc)
    G = BT_GROUP
    face_up = data(alloc_raw, tw, MV_FACE_UP)

    # --- 受付
    def rcp(s, L, base, L2):
        s.begin(base, L)
        s.lock()
        s.msg('バトルタワーへ ようこそ！\\pここでは えらんだ 3びきの ポケモンで\\nつぎつぎと あらわれる トレーナーと\\l7かい つづけて たたかいます')
        s.lab('menu')
        s.message('どちらの クラスに ちょうせん しますか？')
        s.menu(['レベル50', 'オープンレベル', 'せつめいを きく', 'やめる'])
        s.switch(VAR_RESULT, [(0, 'lv50'), (1, 'open'), (2, 'info')])
        s.lab('bye')
        s.msg('また おこし ください！')
        s.release(); s.end()
        s.lab('info')
        s.msg('レベル50クラスは レベル50いかの\\nポケモンで ちょうせん できます\\lあいても みな レベル50です\\pオープンレベルは どんな レベルでも\\nちょうせん できます\\lあいては あなたの いちばん つよい\\lポケモンに あわせて きます\\pバッグの どうぐは つかえません\\nにげる ことも できません\\pけいけんちや おかねは もらえませんが\\nまけても めのまえは まっくらに なりません\\p7にん かちぬくと ごほうびを さしあげます\\nかちぬく ほど あいては つよく なります')
        s.goto('menu')
        s.lab('lv50'); s.setvar(V_LV, 0); s.goto('start')
        s.lab('open'); s.setvar(V_LV, 1)
        s.lab('start')
        s.special(SP_DOJO_COUNT)
        s.cmp(VAR_RESULT, 3); s.goto_if(0, 'few')
        s.msg('たたかう ポケモンを\\n3びき えらんで ください')
        s.fade(1); s.special(SP_DOJO_CHOOSE); s.waitstate()
        s.cmp(VAR_RESULT, 0); s.goto_if(1, 'menu')
        s.cmp(V_LV, 0); s.goto_if(5, 'ok')
        s.native(N['check50'])
        s.cmp(VAR_RESULT, 0); s.goto_if(1, 'over50')
        s.lab('ok')
        s.setvar(0x8004, 0); s.special(SP_DOJO_BEGIN)
        s.native(N['begin'])
        s.setvar(V_STATE, 1)
        s.msg('それでは たたかいの へやへ\\nごあんない します！')
        s.closemsg()
        s.playse(9)
        s.warp(G, 1, *ROOM_IN); s.waitstate(); s.release(); s.end()
        s.lab('over50')
        s.msg('レベル50クラスには\\nレベル50を こえる ポケモンは\\lだせません')
        s.goto('menu')
        s.lab('few')
        s.msg('たたかえる ポケモンが\\n3びき いないと ちょうせん できません')
        s.release(); s.end()
    RCP = sc.build(alloc_raw, r, rcp)

    # --- たたかいの へや（ON_FRAME：V_STATE ＝ 1）
    def room(s, L, base, L2):
        s.begin(base, L)
        s.lockall()
        s.setvar(V_STATE, 4)
        s.move(0xFF, face_up)
        s.setvar(VAR_TEMP_1, 0)
        s.lab('loop')
        s.addvar(VAR_TEMP_1, 1)
        s.special(SP_DOJO_MAKE)
        s.num(0, VAR_TEMP_1)
        s.msg('{STR_VAR_1}せんめ！\\nトレーナーが しょうぶを いどんできた！')
        s.closemsg()
        s.special(SP_DOJO_BATTLE); s.waitstate()
        s.special(SP_DOJO_RESULT)
        s.cmp(VAR_RESULT, 0); s.goto_if(1, 'lost')
        s.cmp(V_LV, 0); s.goto_if(5, 'incop')
        s.addvar(V_STK50, 1); s.goto('inced')
        s.lab('incop'); s.addvar(V_STKOP, 1)
        s.lab('inced')
        s.cmp(VAR_TEMP_1, 7); s.goto_if(4, 'clear')
        s.yesno('おみごと！ ポケモンは かいふく しました\\pつぎの たたかいに すすみますか？')
        s.cmp(VAR_RESULT, 1); s.goto_if(1, 'next')
        s.yesno('ここで やめると れんしょうは\\nとぎれて しまいます\\pほんとうに やめますか？')
        s.cmp(VAR_RESULT, 1); s.goto_if(1, 'retire')
        s.lab('next')
        s.fade(1); s.delay(10); s.fade(0)
        s.goto('loop')
        s.lab('lost'); s.setvar(V_STATE, 3); s.goto('out')
        s.lab('retire'); s.setvar(V_STATE, 3); s.goto('out')
        s.lab('clear'); s.setvar(V_STATE, 2)
        s.lab('out')
        s.closemsg()
        s.warp(G, 0, 11, 9); s.waitstate(); s.releaseall(); s.end()
    ROOM = sc.build(alloc_raw, r, room)

    # --- ロビーに もどった とき（ON_FRAME：V_STATE ＝ 2・3）
    def back(s, L, base, L2):
        s.begin(base, L)
        # 7 にん かちぬいた
        s.lab('clear')
        s.lockall()
        s.setvar(V_STATE, 0)
        s.native(N['end'])
        s.call('best')
        s.msg('7にん かちぬき おめでとう ございます！\\pごほうびを おわたし します！')
        s.cmp(V_LV, 0); s.goto_if(5, 'p_op')
        s.cmp(V_STK50, 42); s.goto_if(4, 'p_long'); s.goto('p_short')
        s.lab('p_op')
        s.cmp(V_STKOP, 42); s.goto_if(4, 'p_long')
        s.lab('p_short')
        s.random(len(PRIZE_SHORT)); s.addvar(VAR_RESULT, PRIZE_SHORT[0]); s.copyvar(0x8004, VAR_RESULT)
        s.goto('give')
        s.lab('p_long')
        s.random(len(PRIZE_LONG))
        for k, it in enumerate(PRIZE_LONG):
            s.cmp(VAR_RESULT, k); s.goto_if(1, 'pl%d' % k)
        for k, it in enumerate(PRIZE_LONG):
            s.lab('pl%d' % k); s.setvar(0x8004, it); s.goto('give')
        s.lab('give')
        s.setorcopy(0x8000, 0x8004); s.setorcopy(0x8001, 1); s.callstd(0)
        s.call('cur')
        s.msg('いま {STR_VAR_1}れんしょう ちゅう です！\\nつぎの ちょうせんも おまちして います！')
        s.releaseall(); s.end()
        # まけた・やめた
        s.lab('lost')
        s.lockall()
        s.setvar(V_STATE, 0)
        s.native(N['end'])
        s.call('best')
        s.call('cur')
        s.msg('おつかれさまでした！\\nこんかいは {STR_VAR_1}れんしょう でした')
        s.cmp(V_LV, 0); s.goto_if(5, 'z_op')
        s.setvar(V_STK50, 0); s.goto('z_end')
        s.lab('z_op'); s.setvar(V_STKOP, 0)
        s.lab('z_end')
        s.msg('また ちょうせん して くださいね！')
        s.releaseall(); s.end()
        # さいこう れんしょうを こうしん
        s.lab('best')
        s.cmp(V_LV, 0); s.goto_if(5, 'b_op')
        s.cmpv(V_STK50, V_BEST50); s.goto_if(3, 'b_ret'); s.copyvar(V_BEST50, V_STK50); s.ret()
        s.lab('b_op')
        s.cmpv(V_STKOP, V_BESTOP); s.goto_if(3, 'b_ret'); s.copyvar(V_BESTOP, V_STKOP)
        s.lab('b_ret'); s.ret()
        s.lab('cur')
        s.cmp(V_LV, 0); s.goto_if(5, 'c_op')
        s.num(0, V_STK50); s.ret()
        s.lab('c_op'); s.num(0, V_STKOP); s.ret()
    BACK = sc.build(alloc_raw, r, back)
    BACK_CLEAR, BACK_LOST = sc.L['clear'], sc.L['lost']

    # --- エニシダ（オーロラチケットは kit_e の スクリプト）
    aurora = getattr(r, 'kit_e', {}).get('aurora_give')

    def scott(s, L, base, L2):
        s.begin(base, L)
        s.lock()
        if aurora:
            s.cmp(V_BEST50, 28); s.goto_if(4, 'give')
            s.cmp(V_BESTOP, 28); s.goto_if(4, 'give')
        s.msg('エニシダ“やあ！ わたしが この\\nバトルタワーの オーナー エニシダだ\\pつよい トレーナーが あつまる\\nこの タワーで れんしょうを\\lかさねて くれたまえ！')
        s.release(); s.end()
        if aurora:
            s.lab('give'); s.call(aurora); s.release(); s.end()
    SCOTT = sc.build(alloc_raw, r, scott)

    # --- きろくの 人
    def rec(s, L, base, L2):
        s.begin(base, L)
        s.lock()
        s.num(0, V_STK50); s.num(1, V_BEST50)
        s.msg('レベル50クラスの きろくです\\nいまの れんしょう {STR_VAR_1}かい\\lさいこう れんしょう {STR_VAR_2}かい')
        s.num(0, V_STKOP); s.num(1, V_BESTOP)
        s.msg('オープンレベルの きろくです\\nいまの れんしょう {STR_VAR_1}かい\\lさいこう れんしょう {STR_VAR_2}かい')
        s.release(); s.end()
    REC = sc.build(alloc_raw, r, rec)

    # --- ふなのり（ロビー → クチバ・クチバ → タワー）
    def sailor_back(s, L, base, L2):
        s.begin(base, L)
        s.lock()
        s.yesno('クチバこうへ もどる ふねに\\nのりますか？')
        s.cmp(VAR_RESULT, 1); s.goto_if(1, 'go')
        s.release(); s.end()
        s.lab('go')
        s.msg('それでは しゅっこう します！')
        s.ferry(SEAG_BT, 0)
    SAILOR_BACK = sc.build(alloc_raw, r, sailor_back)

    def sailor_go(s, L, base, L2):
        s.begin(base, L)
        s.lock()
        s.checkflag(FLAG_SYS_GAME_CLEAR); s.goto_if(0, 'no')
        s.yesno('バトルタワーへ いく ふねに\\nのりますか？')
        s.cmp(VAR_RESULT, 1); s.goto_if(1, 'go')
        s.release(); s.end()
        s.lab('go')
        s.msg('それでは しゅっこう します！')
        s.ferry(0, SEAG_BT)
        s.lab('no')
        s.msg('この ふねは バトルタワーへ いくんだ\\pつよい トレーナーしか いけない\\nところでね\\lチャンピオンに なったら また おいで！')
        s.release(); s.end()
    SAILOR_GO = sc.build(alloc_raw, r, sailor_go)

    # --- マップ：ロビー（トレーナータワーの ロビーの 形）
    tt_ev = u32(r.src, TT_LOBBY_HDR + 4) - R
    tt_obj = u32(r.src, tt_ev + 4) - R
    tt_bg = u32(r.src, tt_ev + 16) - R
    same(r, tt_obj, bytes.fromhex('014d0100040009000308110000000000211b39080000ffff'))
    same(r, tt_obj + 24, bytes.fromhex('022101000e0009000308110000000000561b39080000ffff'))
    same(r, tt_bg, bytes.fromhex('08000a000001000' '0a61c3908'))
    NURSE, MART, PC = 0x391B21, 0x391B56, 0x391CA6
    lobby_objs = [
        objtmpl(1, 0x14D, 4, 9, 8, NURSE),          # かいふくの おねえさん（トレーナータワーと 同じ）
        objtmpl(2, 0x121, 14, 9, 8, MART),          # ショップ（トレーナータワーと 同じ）
        objtmpl(3, 0x121, 11, 7, 8, RCP),           # 受付
        objtmpl(4, 0xDB, 12, 13, 9, SCOTT),         # エニシダ
        objtmpl(5, 0x106, 2, 12, 10, REC),          # きろくの 人
        objtmpl(6, 0x14C, 8, 13, 10, SAILOR_BACK),  # ふなのり
    ]
    lobby_ev = events(alloc_raw, tw, lobby_objs, bgs=bgev(8, 10, PC, kind=1), nb=1)
    lobby_ms = mapscripts(alloc_raw, tw, frame=[(V_STATE, 2, BACK_CLEAR), (V_STATE, 3, BACK_LOST)])
    # たたかいの へや（シバの へやの 形）。あいての 人は シバの いた ところ
    room_ev = events(alloc_raw, tw, [objtmpl(1, 0x10C, 6, 5, 8, 0)])
    room_ms = mapscripts(alloc_raw, tw, frame=[(V_STATE, 1, ROOM)])

    def header(src_hdr, ev, ms):
        h = bytearray(r.src[src_hdr:src_hdr + 0x1C])
        struct.pack_into('<III', h, 4, R + ev, R + ms, 0)
        h[0x14] = MAPSEC_BATTLE_FRONTIER
        h[0x1A] &= ~0x08                      # 地名を 出さない
        h[0x1A] &= ~0x01                      # じてんしゃ なし
        return bytes(h)
    hl = data(alloc_raw, tw, header(TT_LOBBY_HDR, lobby_ev, lobby_ms))
    hr = data(alloc_raw, tw, header(BRUNO_HDR, room_ev, room_ms))
    same(r, MAPGROUPS + 4 * G, W(0))
    grp = data(alloc_raw, tw, P(hl) + P(hr))
    r.put(MAPGROUPS + 4 * G, P(grp), W(0))

    # --- 船の いきさき 11 ＝ バトルタワー
    same(r, SEAG_TABLE, bytes.fromhex('2505262c40040805'))
    same(r, SEAG_TABLE_LIT, P(SEAG_TABLE))
    same(r, SEAG_CMP, b'\x0a\x2b')
    tbl = data(alloc_raw, tw, bytes(r.src[SEAG_TABLE:SEAG_TABLE + 44]) + bytes([G, 0, LOBBY_IN[0], LOBBY_IN[1]]))
    r.put(SEAG_TABLE_LIT, P(tbl), P(SEAG_TABLE))
    r.put(SEAG_CMP, b'\x0b\x2b', b'\x0a\x2b')

    # --- クチバの さんばしに バトルタワーいきの ふなのり（37, 45。ナナシマの ふなのりの となり）
    add_objects(r, alloc_raw, tw, VERMILION_HDR, [(0x14C, 37, 45, 10, SAILOR_GO, 0, 3)])
    return 1


def add_objects(r, alloc_raw, tw, hdr, new):
    """マップの 人の 表に 人を 足す（いまの r.d の 表の うしろに。ほかの 機能が 足した 人も のこす）。
       new: [(gfx, x, y, movementType, script, flag, elevation)]。足した 人の localId を かえす"""
    ev = u32(r.d, hdr + 4) - R
    no = r.d[ev]
    op = u32(r.d, ev + 4) - R
    old = bytes(r.d[op:op + 24 * no]) if no else b''
    if r.d is not None and u32(r.src, hdr + 4) == u32(r.d, hdr + 4):
        assert bytes(r.src[ev:ev + 20]) == bytes(r.d[ev:ev + 20])
    used = {old[24 * k] for k in range(no)}
    ids = []
    objs = old
    lid = max(used | {0}) + 1
    for gfx, x, y, mt, scr, flag, elev in new:
        objs += objtmpl(lid, gfx, x, y, mt, scr, flag, elev)
        ids.append(lid); lid += 1
    assert no + len(new) <= 64
    po = data(alloc_raw, tw, objs)
    ne = data(alloc_raw, tw, bytes([no + len(new)]) + bytes(r.d[ev + 1:ev + 4]) + P(po) + bytes(r.d[ev + 8:ev + 20]))
    r.put(hdr + 4, P(ne), bytes(r.d[hdr + 4:hdr + 8]))
    return ids


# ================================================================
def patch(r, enc, alloc_raw, tw):
    n = 0
    dojo_hooks(r)
    n += battle_tower(r, enc, alloc_raw, tw)
    print('kit_f: プログラム %d バイト、データ %d バイト' % (USED['code'], USED['data']))
    return n
