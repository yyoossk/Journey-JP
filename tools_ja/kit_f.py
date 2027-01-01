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
SAVEBLOCK1_PTR = 0x030054DC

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
SEAG_TABLE = 0xF96DFC            # sSeagallopSpawnLocations（4 バイト × 11）
SEAG_TABLE_LIT = 0x22B024
SEAG_CMP = 0x22AFA4              # cmp r3,#10（いきさきの 数 − 1）
SEAG_BT = 11
LOBBY_IN = (9, 13)               # 船で ついた ところ
LOBBY_BACK = (9, 7)              # たたかいの へやから もどる ところ：受付（11, 7）の カウンター（10, 7）の 前。右を むく
                                 #  （v1.0.3 までは (11, 9) ＝ カウンターの うちがわの あたりの ある マスで、右の (12, 9)・(13, 9) にしか
                                 #   うごけず でられなかった）
ROOM_IN = (6, 9)
V_LOBBY_CHK = 0x4009             # VAR_TEMP_9：ロビーに 入って 1 ど だけ「カウンターの うちがわに いないか」を 見る
                                 #  （マップに 入る たびに 0 に もどる。ロビーの 人・PC の スクリプトは VAR_TEMP を つかわない）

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


def mapscripts(alloc_raw, tw, frame=(), transition=None, onload=None):
    """ON_FRAME（{変数, 値, スクリプト}）・ON_TRANSITION・ON_LOAD の 表"""
    t = b''
    if onload is not None:
        t += b'\x01' + P(onload)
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
PRIZE_LONG = [459, 460, 462, 472, 464, 465, 469, 471, 442]   # ひかりのこな・しろいハーブ・せんせいのツメ・たべのこし・メンタルハーブ・おうじゃのしるし・きあいのハチマキ・ピントレンズ・こだわりハチマキ
MV_FACE_UP = bytes([0x01, 0xFE])
MV_FACE_RIGHT = bytes([0x03, 0xFE])


def lobby_layout(r, alloc_raw, tw):
    """トレーナータワーの ロビーの かたち（レイアウトは gMapLayouts の 番号で よむ ので 写さない）で、船で つく ところから
       歩いて いけない マス（カウンターの うちがわ の かいふく・ショップ・受付の 人の いる ところ など）を、ロビーの
       ON_LOAD の setmetatile で あたり ありに する。かえす：(ON_LOAD の スクリプト, はば, たかさ, 歩ける マスの 表)"""
    lay = u32(r.src, TT_LOBBY_HDR) - R
    w, h = struct.unpack_from('<ii', r.src, lay)
    mp = u32(r.src, lay + 12) - R
    assert (w, h) == (19, 17)
    blk = [u16(r.src, mp + 2 * i) for i in range(w * h)]
    free = lambda x, y: 0 <= x < w and 0 <= y < h and not (blk[y * w + x] >> 10) & 3
    seen, q = {LOBBY_IN}, [LOBBY_IN]
    while q:
        x, y = q.pop()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if n not in seen and free(*n):
                seen.add(n); q.append(n)
    shut = sorted((x, y) for y in range(h) for x in range(w) if free(x, y) and (x, y) not in seen)
    # v1.0.4 の トレーナータワーの ロビーの かたち（ちがえば 止める）
    assert shut == [(4, 9), (5, 9), (7, 6), (7, 7), (11, 6), (11, 7), (12, 9), (13, 9), (14, 9), (16, 9), (17, 9), (18, 9)], shut
    assert LOBBY_BACK in seen and (LOBBY_BACK[0] + 1, LOBBY_BACK[1]) not in seen
    sc = b''.join(b'\xa2' + H(x) + H(y) + H(blk[y * w + x] & 0x3FF) + H(1) for x, y in shut) + b'\x02'
    onload = data(alloc_raw, tw, sc)
    ok = bytes(1 if (x, y) in seen else 0 for y in range(h) for x in range(w))
    return onload, w, h, ok


def battle_tower(r, enc, alloc_raw, tw):
    N = bt_natives(r)
    r.kit_f_end = N['end']
    sc = S(tw, enc)
    G = BT_GROUP
    face_up = data(alloc_raw, tw, MV_FACE_UP)
    face_right = data(alloc_raw, tw, MV_FACE_RIGHT)
    lobby_onload, LW, LH, lok = lobby_layout(r, alloc_raw, tw)
    ok_tab = data(alloc_raw, tw, lok)
    # ロビーで いまの マス（gSaveBlock1Ptr->pos）が 船で つく ところから 歩いて いけない マスなら VAR_RESULT ＝ 1
    N['stuck'] = code(r, '''
        ldr r3, =0x%X
        ldr r3, [r3]
        movs r0, #0
        ldrsh r1, [r3, r0]
        movs r0, #2
        ldrsh r2, [r3, r0]
        movs r0, #1
        cmp r1, #0
        blt 9f
        cmp r1, #%d
        bge 9f
        cmp r2, #0
        blt 9f
        cmp r2, #%d
        bge 9f
        movs r3, #%d
        muls r2, r3
        adds r2, r2, r1
        ldr r3, =0x%X
        ldrb r3, [r3, r2]
        movs r0, #1
        eors r0, r3
9:      ldr r3, =0x%X
        strh r0, [r3]
        bx lr
        .pool
    ''' % (SAVEBLOCK1_PTR, LW, LH, LW, R + ok_tab, VAR_RESULT_ADDR))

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
        s.warp(G, 0, *LOBBY_BACK); s.waitstate(); s.releaseall(); s.end()
        # へやに いるのに ちょうせん して いない（V_STATE ＝ 0）：ロビーの 受付の 前へ
        s.lab('none')
        s.lockall()
        s.warp(G, 0, *LOBBY_BACK); s.waitstate(); s.releaseall(); s.end()
    ROOM = sc.build(alloc_raw, r, room)
    ROOM_NONE = sc.L['none']

    # --- ロビーに もどった とき（ON_FRAME：V_STATE ＝ 2・3）
    def back(s, L, base, L2):
        s.begin(base, L)
        # 7 にん かちぬいた
        s.lab('clear')
        s.lockall()
        s.move(0xFF, face_right)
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
        s.move(0xFF, face_right)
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

    # --- ロビーに 入った とき 1 ど：カウンターの うちがわ など 歩いて でられない マスに いたら 受付の 前へ
    #     （v1.0.3 までに カウンターの うちがわで レポート・オートセーブ した データを たすける）
    def rescue(s, L, base, L2):
        s.begin(base, L)
        s.lockall()
        s.setvar(V_LOBBY_CHK, 1)
        s.native(N['stuck'])
        s.cmp(VAR_RESULT, 1); s.goto_if(1, 'out')
        s.releaseall(); s.end()
        s.lab('out')
        s.warp(G, 0, *LOBBY_BACK); s.waitstate(); s.releaseall(); s.end()
    RESCUE = sc.build(alloc_raw, r, rescue)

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
    lobby_ms = mapscripts(alloc_raw, tw, frame=[(V_LOBBY_CHK, 0, RESCUE), (V_STATE, 2, BACK_CLEAR), (V_STATE, 3, BACK_LOST)],
                          onload=lobby_onload)
    # たたかいの へや（シバの へやの 形）。あいての 人は シバの いた ところ
    room_ev = events(alloc_raw, tw, [objtmpl(1, 0x10C, 6, 5, 8, 0)])
    room_ms = mapscripts(alloc_raw, tw, frame=[(V_STATE, 1, ROOM), (V_STATE, 0, ROOM_NONE)])

    def header(src_hdr, ev, ms):
        h = bytearray(r.src[src_hdr:src_hdr + 0x1C])
        struct.pack_into('<III', h, 4, R + ev, R + ms, 0)
        h[0x14] = r.src[VERMILION_HDR + 0x14]   # 地名は クチバシティ（バトルフロンティア 0x3A だと ホウエンの 地図に なり、
                                                #  そらをとぶの カーソル・地名が ない。トレーナータワーの 0xAF は ナナシマの 地図）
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


def add_objects(r, alloc_raw, tw, hdr, new, old=None):
    """マップの 人の 表に 人を 足す（いまの r.d の 表の うしろに。ほかの 機能が 足した 人も のこす）。
       new: [(gfx, x, y, movementType, script, flag, elevation)]。足した 人の localId を かえす"""
    if old is None:
        ev = u32(r.d, hdr + 4) - R
        evb = bytes(r.d[ev:ev + 20])
        op = u32(r.d, ev + 4) - R
        old = bytes(r.d[op:op + 24 * evb[0]]) if evb[0] else b''
    else:
        evb, old = old
    no = evb[0]
    used = {old[24 * k] for k in range(no)}
    ids = []
    objs = old
    lid = max(used | {0}) + 1
    for gfx, x, y, mt, scr, flag, elev in new:
        objs += objtmpl(lid, gfx, x, y, mt, scr, flag, elev)
        ids.append(lid); lid += 1
    assert no + len(new) <= 64
    po = data(alloc_raw, tw, objs)
    ne = data(alloc_raw, tw, bytes([no + len(new)]) + evb[1:4] + P(po) + evb[8:20])
    r.put(hdr + 4, P(ne), bytes(r.d[hdr + 4:hdr + 8]))
    return ids


def free_old(r, tw, hdrs):
    """これから うつす マップの いまの 人の 表・イベントの 頭を あきに もどす（その マップの 頭から しか 指されていない とき）。
       うつす 前に よび、あとの data() が この あきを つかう。かえすのは {頭: (イベント, 人の 表の 中身)}"""
    import numpy as np
    v = np.frombuffer(bytes(r.d[:len(r.d) // 4 * 4]), dtype='<u4')
    out, n = {}, 0
    for hdr in hdrs:
        ev = u32(r.d, hdr + 4) - R
        no = r.d[ev]
        op = u32(r.d, ev + 4) - R
        out[hdr] = (bytes(r.d[ev:ev + 20]), bytes(r.d[op:op + 24 * no]) if no else b'')
        if ev < 0x2DD508 or op < 0x2DD508:
            continue
        rev = np.nonzero(v == R + ev)[0] * 4
        rop = np.nonzero(v == R + op)[0] * 4
        if list(rev) != [hdr + 4] or (no and list(rop) != [ev + 4]):
            continue
        inside = np.count_nonzero((v > R + ev) & (v < R + ev + 20)) + (np.count_nonzero((v > R + op) & (v < R + op + 24 * no)) if no else 0)
        if inside:
            continue
        r.put(ev, b'\0' * 20); tw.free.add(ev, ev + 20); n += 20
        if no:
            r.put(op, b'\0' * (24 * no)); tw.free.add(op, op + 24 * no); n += 24 * no
    USED['data'] -= n
    return out, n


# ================================================================ #49 マスタートレーナー
MASTER_JSON = os.path.join(HERE, 'kit_f_master.json')   # testkit/kit_f/gen_master.py が FRLG+ と キットの 文から 作る
# かった しるし（152 こ。0 ＝ オーキド、1〜151 ＝ ポケモン）：FRLG の 名前の ない フラグ（FLAG_0x…）で、スクリプト・マップの 人の
# どこにも 出てこない もの（日ごとに もどる 0x390〜0x3CF・かくれた どうぐの 0x3E8〜 は さける）
M_FLAGS = list(range(0x101, 0x154)) + list(range(0x309, 0x343)) + list(range(0x35D, 0x368))
F_HIDE = 0x368                   # マスタートレーナー・あんないの 子を かくす（マップに 入る たびに「殿堂入り していない」と 同じに する）
V_TITLE = 0x40D2                 # よんで もらう しょうごう（0 なし、1〜151、152 グランドマスター）
SP8006, SP8009 = 0x0200483E, 0x02004838
MEMCPY = 0x2238
REDUCE_PARTY = 0x22A190
HEAL_PARTY = 0x229D88
GET_MON_DATA = 0x1EC9AC
FLAG_SET, FLAG_CLEAR = 0x1390DC, 0x139194
START_DOJO_BATTLE = 0x0C01BC     # (トレーナー, ダブル, かった ときの 文, まけた ときの 文, [sp] 終わりの 関数)
DOJO_BATTLE_CB = 0x240374
TRAINERS = 0x58F66C              # gTrainers[1]（0x34 × 674）
SPECIES_INFO = 0x9C5278          # gSpeciesInfo（0x108 おき。+0x18 とくせい[3]、+0x2C 名前）
TRANSITION = 0x227424            # RunOnTransitionMapScript（push {r4,r5,lr} ; movs r0,#3 ; bl 0x22730C）
TRANSITION_OLD = bytes.fromhex('30b50320fff770ff')
MAPSCRIPT_TABLE = 0x22730C
OAK_TRAINER = 397                # Journey の つかっていない トレーナー「オーキド」（もとの FRLG の もの）
LAB_HDR = 0x133AF4C              # オーキドの けんきゅうじょ（38-3）
LAB_OAK_SCRIPT = 0x3A7B29
REC = 0x38                       # 1 ぴき ぶん：TrainerMon 0x24・名前 11・しゅるいの 番号 1・どりょくち 6・あき 2
HP_IVS = {1: (31, 31, 30, 31, 31, 30), 2: (31, 31, 31, 31, 30, 30), 3: (31, 31, 31, 30, 30, 30), 4: (31, 31, 30, 30, 30, 30),
          5: (31, 31, 31, 30, 31, 30), 6: (31, 31, 30, 30, 31, 30), 7: (31, 30, 31, 31, 30, 31), 8: (31, 31, 31, 30, 31, 31),
          9: (31, 31, 30, 30, 30, 31), 10: (31, 31, 31, 31, 30, 31), 11: (31, 31, 31, 30, 30, 31)}   # キットの sHiddenPowerIVs
DUP_LOSS = ['うふふ！ やっぱり わたしの かちね！', 'ははは！ おれの かちだ！', 'がっはっは！ おれの かちだ！',
            'やったー！ ぼくの かちだ！', 'ふふふ…… わたしの かちだ']
MUS_LEVEL_UP, MUS_EVOLVED = 0x16F, 0x170   # 道場の スクリプトと 同じ ファンファーレ


def _ivs(v):
    t = HP_IVS.get(v) or ((31,) * 6 if v == 255 else (v,) * 6)
    return t[0] | t[1] << 5 | t[2] << 10 | t[3] << 15 | t[4] << 20 | t[5] << 25


def _trainer_mon(r, m, ev_at):
    ab = struct.unpack_from('<3H', r.src, SPECIES_INFO + 0x108 * m['species'] + 0x18)
    ability = ab[m['ability']] if ab[m['ability']] else ab[0]
    b = (W(0) + P(ev_at) + W(_ivs(m['iv'])) + b''.join(H(x) for x in (m['moves'] + [0] * 4)[:4]) + H(m['species']) + H(m['item'])
         + H(ability) + bytes([m['lvl'], 0x1C, 255, m['nature'] & 0x1F, 0, 0x0A]) + W(0))
    assert len(b) == 0x24
    return b


def master_natives(r, rec, ctab, txt, ftab):
    N = {}
    # 道場の 入れ物に マスターの 1 ぴきを 入れ、てもちを せんとうの 1 ぴきに（あとで kit_f の おわり（N['end']）が もどす）
    N['setup'] = code(r, _calls('''
        push {r4, r5, lr}
        ldr r4, =0x%X
        movs r0, r4
        movs r1, #0
        movs r2, #0xD6
        lsls r2, #1
        CALL_MEMSET
        ldr r0, =0x5356
        strh r0, [r4]
        ldr r0, =0x270
        strh r0, [r4, #6]
        movs r0, #2
        strb r0, [r4, #0xA]
        ldr r1, =0x%X
        movs r0, #3
        strb r0, [r1]
        ldr r0, =0x%X
        ldrh r0, [r0]
        movs r1, #0x%X
        muls r0, r1
        ldr r5, =0x%X
        adds r5, r5, r0
        adds r0, r5, #0
        adds r0, #0x2F
        ldrb r1, [r0]
        movs r0, #0x34
        muls r1, r0
        ldr r0, =0x%X
        adds r1, r1, r0
        movs r0, r4
        adds r0, #0xF8
        movs r2, #0x34
        CALL_MEMCPY
        movs r0, r4
        adds r0, #0xFF
        adds r0, #0x19
        movs r1, r5
        adds r1, #0x24
        movs r2, #11
        CALL_MEMCPY
        movs r0, r4
        adds r0, #0xFF
        adds r0, #0x2D
        movs r1, r5
        movs r2, #0x24
        CALL_MEMCPY
        CALL_SAVE
        ldr r0, =0x%X
        movs r1, #1
        strb r1, [r0]
        movs r1, #0
        strb r1, [r0, #1]
        strb r1, [r0, #2]
        strb r1, [r0, #3]
        CALL_REDUCE
        CALL_HEAL
        CALL_REFRESH
        pop {r4, r5}
        pop {r0}
        bx r0
    ''' % (DOJO, MODE, SP8009, REC, R + rec, R + ctab, SEL_ORDER),
        {'CALL_MEMSET': MEMSET, 'CALL_MEMCPY': MEMCPY, 'CALL_SAVE': SAVE_PARTY, 'CALL_REDUCE': REDUCE_PARTY,
         'CALL_HEAL': HEAL_PARTY, 'CALL_REFRESH': PARTY_REFRESH}))
    # たたかう（道場の 0x2AD と 同じ。文は しゅるい（VAR_0x8006）ごと）
    N['battle'] = code(r, '''
        push {r4, lr}
        sub sp, #4
        ldr r3, =0x%X
        movs r2, #1
        strb r2, [r3, #3]
        ldrh r0, [r3, #6]
        movs r1, #0
        ldr r2, =0x%X
        ldrh r2, [r2]
        lsls r2, #3
        ldr r3, =0x%X
        adds r3, r3, r2
        ldr r2, [r3]
        ldr r3, [r3, #4]
        ldr r4, =0x%X
        str r4, [sp]
        ldr r4, =0x%X
        mov r12, r4
        bl 8f
        add sp, #4
        pop {r4}
        pop {r0}
        bx r0
8:      bx r12
        .pool
    ''' % (DOJO, SP8006, R + txt, R + DOJO_BATTLE_CB + 1, R + START_DOJO_BATTLE + 1))
    # せんとうの ポケモンが VAR_0x8009 か → VAR_RESULT
    N['lead'] = code(r, _calls('''
        push {lr}
        ldr r0, =0x%X
        movs r1, #0x48
        CALL_GMD
        ldr r1, =0x%X
        ldrh r1, [r1]
        subs r0, r0, r1
        rsbs r1, r0, #0
        adcs r0, r1
        ldr r1, =0x%X
        strh r0, [r1]
        pop {r0}
        bx r0
    ''' % (PARTY, SP8009, VAR_RESULT_ADDR), {'CALL_GMD': GET_MON_DATA}))
    # せんとうの ポケモンの どりょくち 合計 ≧ 100 → VAR_RESULT
    N['evs'] = code(r, _calls('''
        push {r4, r5, lr}
        movs r4, #0x21
        movs r5, #0
1:      ldr r0, =0x%X
        movs r1, r4
        CALL_GMD
        adds r5, r5, r0
        adds r4, #1
        cmp r4, #0x27
        bne 1b
        movs r0, #0
        cmp r5, #100
        blo 2f
        movs r0, #1
2:      ldr r1, =0x%X
        strh r0, [r1]
        pop {r4, r5}
        pop {r0}
        bx r0
    ''' % (PARTY, VAR_RESULT_ADDR), {'CALL_GMD': GET_MON_DATA}))
    # かった しるし：get（→ VAR_RESULT）・set（VAR_0x8009 の）
    N['get'] = code(r, _calls('''
        push {lr}
        ldr r0, =0x%X
        ldrh r0, [r0]
        lsls r0, #1
        ldr r1, =0x%X
        ldrh r0, [r1, r0]
        CALL_FLAGGET
        ldr r1, =0x%X
        strh r0, [r1]
        pop {r0}
        bx r0
    ''' % (SP8009, R + ftab, VAR_RESULT_ADDR), {'CALL_FLAGGET': FLAG_GET}))
    N['set'] = code(r, _calls('''
        push {lr}
        ldr r0, =0x%X
        ldrh r0, [r0]
        lsls r0, #1
        ldr r1, =0x%X
        ldrh r0, [r1, r0]
        CALL_FLAGSET
        pop {r0}
        bx r0
    ''' % (SP8009, R + ftab), {'CALL_FLAGSET': FLAG_SET}))
    # しょうごうの かず（1〜151 の かった しるし）→ VAR_RESULT
    N['count'] = code(r, _calls('''
        push {r4, r5, lr}
        movs r4, #1
        movs r5, #0
1:      lsls r0, r4, #1
        ldr r1, =0x%X
        ldrh r0, [r1, r0]
        CALL_FLAGGET
        adds r5, r5, r0
        adds r4, #1
        cmp r4, #152
        bne 1b
        ldr r1, =0x%X
        strh r5, [r1]
        pop {r4, r5}
        pop {r0}
        bx r0
    ''' % (R + ftab, VAR_RESULT_ADDR), {'CALL_FLAGGET': FLAG_GET}))
    return N


def class_gfx(r):
    """マップの トレーナーの 人の すがた（しゅるい・おんなの子 ごとに いちばん 多い もの）"""
    import collections
    from fr_align import maps
    c = collections.defaultdict(collections.Counter)
    d = r.src
    for h in maps(d):
        ev = u32(d, h + 4) - R; no = d[ev]; op = u32(d, ev + 4) - R
        for k in range(no):
            o = op + 24 * k; gfx = u16(d, o + 1); sc = u32(d, o + 16)
            if not R <= sc < R + len(d): continue
            s = sc - R
            if d[s] == 0x5C:
                tid = u16(d, s + 3)
                if tid < 674:
                    e = d[TRAINERS + 0x34 * tid:TRAINERS + 0x34 * tid + 0x34]
                    c[(e[0x1C], bool(e[0x1D] & 0x20) or e[0x1F] == 114)][gfx] += 1
    return {k: v.most_common(1)[0][0] for k, v in c.items()}


def master_trainers(r, enc, alloc_raw, tw, end_native):
    J = json.load(open(MASTER_JSON, encoding='utf-8'))
    T = J['texts']
    tr = {int(k): v for k, v in J['trainers'].items()}
    NB = set(J['nobattle'])
    assert len(M_FLAGS) == 152
    ftab = data(alloc_raw, tw, b''.join(H(f) for f in M_FLAGS))
    # --- トレーナーの 形（しゅるいごと。Journey の いちばん 多い 絵の トレーナーを 写して、どうぐ・名前を 消す）
    classes = sorted({(t['jcls'], t['female']) for t in tr.values()})
    cidx = {c: i for i, c in enumerate(classes)}
    import collections
    cpic, cent = {}, {}
    for i in range(674):
        e = r.src[TRAINERS + 0x34 * i:TRAINERS + 0x34 * i + 0x34]
        cpic.setdefault(e[0x1C], collections.Counter())[e[0x1F]] += 1
        cent.setdefault((e[0x1C], e[0x1F]), e)
    ct = b''
    for jc, fem in classes:
        pic = cpic[jc].most_common(1)[0][0]
        if jc == 0x5F and fem: pic = 114
        e = bytearray(cent[(jc, pic)])
        e[0:0x18] = b'\0' * 0x18                  # AI・てもち・どうぐ・はじめの じょうたい
        e[0x1D] &= 0x1F
        if fem: e[0x1D] |= 0x20
        e[0x20:0x34] = b'\xff' + b'\0' * 19
        ct += bytes(e)
    ctab = data(alloc_raw, tw, ct)
    # --- 1 ぴきずつ（151。たたかわない 6 ぴきは 0）
    rec = data(alloc_raw, tw, b'\0' * (REC * 152))
    for sp in range(1, 152):
        if sp not in tr:
            continue
        t = tr[sp]
        at = rec + REC * sp
        nm = enc(t['name']) + b'\xff'
        assert len(nm) <= 11, t['name']
        b = (_trainer_mon(r, t['mon'], at + 0x30) + nm.ljust(11, b'\0') + bytes([cidx[(t['jcls'], t['female'])]])
             + bytes(t['mon']['evs']) + b'\0\0')
        assert len(b) == REC
        r.put(at, b)
    txt = data(alloc_raw, tw, b''.join(P(text(tw, enc, T['BattleLoss%d' % k])) + P(text(tw, enc, DUP_LOSS[k])) for k in range(5)))
    N = master_natives(r, rec, ctab, txt, ftab)

    sc = S(tw, enc)
    # --- しゅるいごとの 話す スクリプト（VAR_0x8009 ＝ ポケモン、VAR_0x8006 ＝ しゅるい）
    common = []
    for k in range(5):
        def body(s, L, base, L2, k=k):
            s.begin(base, L)
            s.lock()
            s.species(0, 0x8009)
            s.native(N['get']); s.copyvar(0x8007, VAR_RESULT)
            s.msg(T['Intro%d' % k])
            s.native(N['lead'])
            s.cmp(VAR_RESULT, 1); s.goto_if(1, 'have')
            s.msg(T['NoMon%d' % k]); s.release(); s.end()
            s.lab('have')
            s.cmp(0x8007, 1); s.goto_if(1, 'askt')
            s.yesno(T['Ask%d' % k]); s.goto('asked')
            s.lab('askt'); s.yesno(T['AskT%d' % k])
            s.lab('asked')
            s.cmp(VAR_RESULT, 1); s.goto_if(1, 'go')
            s.msg(T['Declined%d' % k]); s.release(); s.end()
            s.lab('go')
            s.msg(T['Accepted%d' % k]); s.closemsg()
            s.native(N['setup'])
            s.native(N['battle']); s.waitstate()
            s.copyvar(0x8004, VAR_RESULT)
            s.native(end_native)
            s.species(0, 0x8009)
            s.cmp(0x8004, 1); s.goto_if(1, 'won')
            s.msg(T['Lost%d' % k]); s.release(); s.end()
            s.lab('won')
            s.cmp(0x8007, 1); s.goto_if(1, 'again')
            s.msg(T['GiveTitle%d' % k])
            s.native(N['set'])
            s.message(T['EarnTitle']); s.fanfare(MUS_LEVEL_UP); s.raw(b'\x6d')
            s.msg(T['Another%d' % k]); s.release(); s.end()
            s.lab('again'); s.msg(T['AfterWon%d' % k]); s.release(); s.end()
        common.append(sc.build(alloc_raw, r, body))

    # メタモン・3 とり・ミュウツー・ミュウ：どりょくち 100 いじょうの おなじ ポケモンを みせる（キットと 同じ）
    def nobattle(s, L, base, L2):
        s.begin(base, L)
        s.lock()
        s.species(0, 0x8009)
        s.native(N['get'])
        s.cmp(VAR_RESULT, 1); s.goto_if(1, 'have')
        s.msg(T['Intro4'])
        s.msg(T['SeePowerfulMon'])
        s.native(N['lead']); s.cmp(VAR_RESULT, 1); s.goto_if(5, 'rel')
        s.native(N['evs']); s.cmp(VAR_RESULT, 1); s.goto_if(5, 'rel')
        s.msg(T['ShowPowerfulMon'])
        s.native(N['set'])
        s.message(T['EarnTitle']); s.fanfare(MUS_LEVEL_UP); s.raw(b'\x6d')
        s.lab('rel'); s.release(); s.end()
        s.lab('have'); s.msg(T['HaveTitleNoBattle']); s.release(); s.end()
    NOB = sc.build(alloc_raw, r, nobattle)

    # 1 ぴきごとの 入口：setvar 0x8009 sp ; setvar 0x8006 しゅるい ; goto
    entry = {}
    base = data(alloc_raw, tw, b'\0' * (16 * 152))
    for sp in range(1, 152):
        at = base + 16 * sp
        cls, to = (4, NOB) if sp in NB else (tr[sp]['scls'], common[tr[sp]['scls']])
        b = b'\x16' + H(0x8009) + H(sp) + b'\x16' + H(0x8006) + H(cls) + b'\x05' + P(to)
        r.put(at, b.ljust(16, b'\x02'))
        entry[sp] = at

    # --- マップに おく
    gfxc = class_gfx(r)
    bymap = {}
    for p in J['place']:
        sp = p['sp']
        if sp in NB:
            gfx = gfxc.get((0x5B, False), 0x11A)
        elif p['water']:
            gfx = 0x10F if p['swim'] else 0x111
        else:
            gfx = gfxc.get((tr[sp]['jcls'], tr[sp]['female']), 0x10C)
        bymap.setdefault((p['g'], p['n']), []).append((gfx, p['x'], p['y'], p['mt'], entry[sp], F_HIDE, p['elev']))
    X = J['extra']

    # あんないの 子（マサラタウン）・しょうごうの 人（タマムシマンション 3F）
    def guide(s, L, base, L2):
        s.begin(base, L)
        s.lock()
        s.msg(T['GuideIntro']); s.msg(T['GuideWho']); s.msg(T['GuideHow']); s.msg(T['GuideTitles'])
        s.release(); s.end()
    GUIDE = sc.build(alloc_raw, r, guide)

    def titler(s, L, base, L2):
        s.begin(base, L)
        s.lock()
        s.native(N['count'])
        s.cmp(VAR_RESULT, 0); s.goto_if(1, 'none')
        s.cmp(V_TITLE, 0); s.goto_if(1, 'w0')
        s.cmp(V_TITLE, 152); s.goto_if(1, 'wg')
        s.species(1, V_TITLE)
        s.msg(T['TitleGiverWelcomeTitle']); s.goto('menu')
        s.lab('wg'); s.raw(b'\x85\x01' + P(s.t('グランド'))); s.msg(T['TitleGiverWelcomeTitle']); s.goto('menu')
        s.lab('w0'); s.msg(T['TitleGiverWelcomeNoTitle'])
        s.lab('menu')
        s.raw(b'\xe4' + P(s.t('しょうごう なし')) + H(0))                                 # dynmultipush
        for sp in range(1, 152):
            s.checkflag(M_FLAGS[sp]); s.goto_if(0, 'n%d' % sp)
            s.raw(b'\xe4' + P(SPECIES_INFO + 0x2C + 0x108 * sp) + H(sp))               # ポケモンの 名前（gSpeciesInfo の 中）
            s.lab('n%d' % sp)
        s.checkflag(M_FLAGS[0]); s.goto_if(0, 'ng')
        s.raw(b'\xe4' + P(s.t('グランドマスター')) + H(152))
        s.lab('ng')
        s.raw(b'\xe3' + H(0) + H(0) + b'\x00\x05\x00' + H(0) + b'\x06\x01' + W(0))      # dynmultistack
        s.cmp(VAR_RESULT, 127); s.goto_if(1, 'b')
        s.copyvar(V_TITLE, VAR_RESULT)
        s.cmp(V_TITLE, 0); s.goto_if(1, 'c0')
        s.cmp(V_TITLE, 152); s.goto_if(1, 'cg')
        s.species(1, V_TITLE); s.msg(T['TitleGiverChoseMon']); s.release(); s.end()
        s.lab('c0'); s.msg(T['TitleGiverChoseNone']); s.release(); s.end()
        s.lab('cg'); s.msg(T['TitleGiverChoseGrand']); s.release(); s.end()
        s.lab('b'); s.msg(T['TitleGiverPressedB']); s.release(); s.end()
        s.lab('none'); s.msg(T['TitleGiverNoTitles']); s.release(); s.end()
    TITLER = sc.build(alloc_raw, r, titler)
    pt, cd = X['PalletTown'], X['CeladonCity_Condominiums_3F']
    bymap.setdefault((pt['g'], pt['n']), []).append((gfxc.get((0x42, False), 0x13D), pt['x'], pt['y'], pt['mt'], GUIDE, F_HIDE, 3))
    bymap.setdefault((cd['g'], cd['n']), []).append((0x14B, cd['x'], cd['y'], cd['mt'], TITLER, 0, 3))
    hdrs = {k: u32(r.d, u32(r.d, MAPGROUPS + 4 * k[0]) - R + 4 * k[1]) - R for k in bymap}
    olds, nfree = free_old(r, tw, sorted(set(hdrs.values())))
    print('kit_f: うつす まえの 人の 表を あきに %d バイト' % nfree)
    for k, objs in sorted(bymap.items()):
        add_objects(r, alloc_raw, tw, hdrs[k], objs, olds[hdrs[k]])

    # --- マップに 入る たびに F_HIDE ＝ 殿堂入り していない
    same(r, TRANSITION, TRANSITION_OLD)
    r.hook(TRANSITION, TRANSITION_OLD, _calls('''
        push {r4, r5, lr}
        ldr r0, =0x%X
        CALL_FLAGGET
        movs r4, r0
        ldr r0, =0x%X
        cmp r4, #0
        beq 1f
        CALL_FLAGCLEAR
        b 2f
1:      CALL_FLAGSET
2:      movs r0, #3
        CALL_TABLE
        ldr r3, =RET
        bx r3
    ''' % (FLAG_SYS_GAME_CLEAR, F_HIDE), {'CALL_FLAGGET': FLAG_GET, 'CALL_FLAGCLEAR': FLAG_CLEAR, 'CALL_FLAGSET': FLAG_SET,
                                           'CALL_TABLE': MAPSCRIPT_TABLE}))
    USED['code'] += 64

    # --- オーキドはかせ：151 の しょうごうが そろったら しょうぶ（トレーナー 397 を キットの 6 ぴきに）
    oak(r, enc, alloc_raw, tw, J, T, N, sc)
    return 1


def oak(r, enc, alloc_raw, tw, J, T, N, sc):
    e = TRAINERS + 0x34 * OAK_TRAINER
    same(r, e + 0x1C, bytes.fromhex('6a000899'))
    old_party = u32(r.src, e + 8)
    same(r, e + 8, W(old_party))
    mons = J['oak']
    evs = data(alloc_raw, tw, b''.join(bytes(m['evs']) for m in mons).ljust(36, b'\0'))
    pp = data(alloc_raw, tw, b''.join(_trainer_mon(r, m, evs + 6 * i) for i, m in enumerate(mons)))
    r.put(e + 8, P(pp), W(old_party))
    r.put(e + 0x1E, bytes([(r.src[e + 0x1E] & ~0x38) | (6 << 3)]), r.src[e + 0x1E:e + 0x1F])

    def oaks(s, L, base, L2):
        s.begin(base, L)
        s.setvar(0x8009, 0)
        s.native(N['get']); s.cmp(VAR_RESULT, 1); s.goto_if(1, 'orig')
        s.native(N['count']); s.cmp(VAR_RESULT, 151); s.goto_if(5, 'orig')
        s.lock()
        s.yesno(T['OakAskBattle'])
        s.cmp(VAR_RESULT, 1); s.goto_if(1, 'battle')
        s.msg(T['OakAtLeastLetMe']); s.release(); s.end()
        s.lab('battle')
        s.msg(T['OakStartBattle']); s.closemsg()
        # trainerbattle_no_intro（音楽・つづける・フラグを みない）
        s.raw(b'\x5c' + bytes([0x94, 0]) + H(OAK_TRAINER) + W(0) + P(s.t(T['OakDefeat'])) + W(0) + b'\0\0' + H(0) + W(0) * 5)
        s.setvar(0x8009, 0); s.native(N['set'])
        s.msg(T['OakWonBattle'])
        s.message(T['GrandMasterEarnTitle']); s.fanfare(MUS_EVOLVED); s.raw(b'\x6d')
        s.release(); s.end()
        s.lab('orig'); s.goto(LAB_OAK_SCRIPT)
    OAK = sc.build(alloc_raw, r, oaks)
    # 名前の窓に「オーキド」（Journey の オーキドの 文と 同じに。話し手の 表に 足す やりかたは kit_c の むげんスプレーと 同じ）
    from kit_c import SPEAKER_LIT, OAK_TEXT
    sp, sn = u32(r.d, SPEAKER_LIT) - R, u32(r.d, SPEAKER_LIT + 4)
    rows = [bytes(r.d[sp + 12 * i:sp + 12 * i + 12]) for i in range(sn)]
    oak_row = next(x for x in rows if u32(x, 0) == OAK_TEXT)
    for k in ('OakAskBattle', 'OakAtLeastLetMe', 'OakStartBattle', 'OakWonBattle'):
        rows.append(W(R + sc.T[T[k]]) + oak_row[4:])
    nt = data(alloc_raw, tw, b''.join(rows))
    r.put(SPEAKER_LIT, struct.pack('<II', R + nt, len(rows)), struct.pack('<II', R + sp, sn))
    ev = u32(r.d, LAB_HDR + 4) - R
    op = u32(r.d, ev + 4) - R
    o = op + 24 * 3
    same(r, o, bytes.fromhex('04250100060003000308110000000000297b3a082b00ffff'))
    r.put(o + 16, P(OAK), P(LAB_OAK_SCRIPT))


# ================================================================
def patch(r, enc, alloc_raw, tw):
    n = 0
    dojo_hooks(r)
    n += battle_tower(r, enc, alloc_raw, tw)
    n += master_trainers(r, enc, alloc_raw, tw, r.kit_f_end)
    print('kit_f: プログラム %d バイト、データ %d バイト' % (USED['code'], USED['data']))
    return n
