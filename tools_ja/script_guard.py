# イベントスクリプトの命令のバイトを集める（文章のポインタの付けかえで、スクリプトをこわさないため）
#
#   bad_slots(d) → スクリプトの命令の中のバイトの場所の集まり（本物のポインタの引数は入れない）
#   ptr_slots(d) → 本物のポインタの引数（文章・スクリプト・動き・店の表など）の始まりの場所
#
# 英語版の ROM（roms/journey.gba）のマップの表 → イベント（人・踏むと動く所・看板）と
# マップのスクリプト（2/4 の条件つきの表も）、std スクリプトの表から、命令を 1 つずつ読んでたどる。
# goto/call/goto_if/call_if、trainerbattle のあとのスクリプト、dynmultichoice の文章もたどる。
#
# Journey のスクリプトの命令の表（v1.0.4 は 0x2EA394。v1.0.1 は 0x34CE8C、0x00〜0xEA の 235 個）はエメラルド
# （pokeemerald-expansion）の番号。引数の長さは、ROM の中の各命令の処理（Thumb）を見て合わせた。
# 知らない命令・おかしな命令が出たら、その道はそこでやめる（そこまでのバイトだけ数える）。
#
#   python3 -I tools_ja/script_guard.py [日本語版.gba]   … 英語版とくらべて、こわれたスクリプトを表示
import os, sys, struct, collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

R = 0x08000000

# 引数の種類: B=1 H=2 W=4（値） / ポインタ（4）: P=スクリプト T=文章 M=動き S=店の表 N=C の関数 X=その他
OPS = {
    0x00: ('nop', ''), 0x01: ('nop1', ''), 0x02: ('end', ''), 0x03: ('return', ''),
    0x04: ('call', 'P'), 0x05: ('goto', 'P'), 0x06: ('goto_if', 'BP'), 0x07: ('call_if', 'BP'),
    0x08: ('gotostd', 'B'), 0x09: ('callstd', 'B'), 0x0A: ('gotostd_if', 'BB'), 0x0B: ('callstd_if', 'BB'),
    0x0C: ('returnram', ''), 0x0D: ('endram', ''), 0x0E: ('setmysteryeventstatus', 'B'),
    0x0F: ('loadword', 'BT'), 0x10: ('loadbyte', 'BB'), 0x11: ('setptr', 'BW'), 0x12: ('loadbytefromptr', 'BW'),
    0x13: ('setptrbyte', 'BW'), 0x14: ('copylocal', 'BB'), 0x15: ('copybyte', 'WW'),
    0x16: ('setvar', 'HH'), 0x17: ('addvar', 'HH'), 0x18: ('subvar', 'HH'), 0x19: ('copyvar', 'HH'),
    0x1A: ('setorcopyvar', 'HH'), 0x1B: ('compare_local_to_local', 'BB'), 0x1C: ('compare_local_to_value', 'BB'),
    0x1D: ('compare_local_to_addr', 'BW'), 0x1E: ('compare_addr_to_local', 'WB'),
    0x1F: ('compare_addr_to_value', 'WB'), 0x20: ('compare_addr_to_addr', 'WW'),
    0x21: ('compare_var_to_value', 'HH'), 0x22: ('compare_var_to_var', 'HH'),
    0x23: ('callnative', 'N'), 0x24: ('gotonative', 'N'), 0x25: ('special', 'H'), 0x26: ('specialvar', 'HH'),
    0x27: ('waitstate', ''), 0x28: ('delay', 'H'), 0x29: ('setflag', 'H'), 0x2A: ('clearflag', 'H'),
    0x2B: ('checkflag', 'H'), 0x2C: ('initclock', 'HH'), 0x2D: ('dotimebasedevents', ''), 0x2E: ('gettime', ''),
    0x2F: ('playse', 'H'), 0x30: ('waitse', ''), 0x31: ('playfanfare', 'H'), 0x32: ('waitfanfare', ''),
    0x33: ('playbgm', 'HB'), 0x34: ('savebgm', 'H'), 0x35: ('fadedefaultbgm', ''), 0x36: ('fadenewbgm', 'H'),
    0x37: ('fadeoutbgm', 'B'), 0x38: ('fadeinbgm', 'B'),
    0x39: ('warp', 'BBBHH'), 0x3A: ('warpsilent', 'BBBHH'), 0x3B: ('warpdoor', 'BBBHH'), 0x3C: ('warphole', 'BB'),
    0x3D: ('warpteleport', 'BBBHH'), 0x3E: ('setwarp', 'BBBHH'), 0x3F: ('setdynamicwarp', 'BBBHH'),
    0x40: ('setdivewarp', 'BBBHH'), 0x41: ('setholewarp', 'BBBHH'), 0x42: ('getplayerxy', 'HH'),
    0x43: ('getpartysize', ''), 0x44: ('additem', 'HH'), 0x45: ('removeitem', 'HH'), 0x46: ('checkitemspace', 'HH'),
    0x47: ('checkitem', 'HH'), 0x48: ('checkitemtype', 'H'), 0x49: ('addpcitem', 'HH'), 0x4A: ('checkpcitem', 'HH'),
    0x4B: ('adddecoration', 'H'), 0x4C: ('removedecoration', 'H'), 0x4D: ('checkdecor', 'H'),
    0x4E: ('checkdecorspace', 'H'), 0x4F: ('applymovement', 'HM'), 0x50: ('applymovementat', 'HMBB'),
    0x51: ('waitmovement', 'H'), 0x52: ('waitmovementat', 'HBB'), 0x53: ('removeobject', 'H'),
    0x54: ('removeobjectat', 'HBB'), 0x55: ('addobject', 'H'), 0x56: ('addobjectat', 'HBB'),
    0x57: ('setobjectxy', 'HHH'), 0x58: ('showobjectat', 'HBB'), 0x59: ('hideobjectat', 'HBB'),
    0x5A: ('faceplayer', ''), 0x5B: ('turnobject', 'HB'), 0x5C: ('trainerbattle', None),
    0x5D: ('dotrainerbattle', ''), 0x5E: ('gotopostbattlescript', ''), 0x5F: ('gotobeatenscript', ''),
    0x60: ('checktrainerflag', 'H'), 0x61: ('settrainerflag', 'H'), 0x62: ('cleartrainerflag', 'H'),
    0x63: ('setobjectxyperm', 'HHH'), 0x64: ('copyobjectxytoperm', 'H'), 0x65: ('setobjectmovementtype', 'HB'),
    0x66: ('waitmessage', ''), 0x67: ('message', 'T'), 0x68: ('closemessage', ''), 0x69: ('lockall', ''),
    0x6A: ('lock', ''), 0x6B: ('releaseall', ''), 0x6C: ('release', ''), 0x6D: ('waitbuttonpress', ''),
    0x6E: ('yesnobox', 'BB'), 0x6F: ('multichoice', 'BBBB'), 0x70: ('multichoicedefault', 'BBBBB'),
    0x71: ('multichoicegrid', 'BBBBB'), 0x72: ('drawbox', ''), 0x73: ('erasebox', 'BBBB'),
    0x74: ('drawboxtext', 'BBBB'), 0x75: ('showmonpic', 'HBB'), 0x76: ('hidemonpic', ''),
    0x77: ('showcontestpainting', 'B'), 0x78: ('braillemessage', 'X'), 0x79: ('nop1(givemon)', ''),
    0x7A: ('giveegg', 'H'), 0x7B: ('setmonmove', 'BBH'), 0x7C: ('checkpartymove', 'H'),
    0x7D: ('bufferspeciesname', 'BH'), 0x7E: ('bufferleadmonspeciesname', 'B'), 0x7F: ('bufferpartymonnick', 'BH'),
    0x80: ('bufferitemname', 'BH'), 0x81: ('bufferdecorationname', 'BH'), 0x82: ('buffermovename', 'BH'),
    0x83: ('buffernumberstring', 'BH'), 0x84: ('bufferstdstring', 'BH'), 0x85: ('bufferstring', 'BT'),
    0x86: ('pokemart', 'S'), 0x87: ('pokemartdecoration', 'S'), 0x88: ('pokemartdecoration2', 'S'),
    0x89: ('playslotmachine', 'H'), 0x8A: ('setberrytree', 'BBB'), 0x8B: ('choosecontestmon', ''),
    0x8C: ('startcontest', ''), 0x8D: ('showcontestresults', ''), 0x8E: ('contestlinktransfer', ''),
    0x8F: ('random', 'H'),
    # お金・コインの箱は expansion の形（使われない引数をはぶいたもの。処理を見て確かめた）
    0x90: ('addmoney', 'W'), 0x91: ('removemoney', 'W'), 0x92: ('checkmoney', 'W'), 0x93: ('showmoneybox', 'BB'),
    0x94: ('hidemoneybox', ''), 0x95: ('updatemoneybox', ''), 0x96: ('getpokenewsactive', 'H'),
    0x97: ('fadescreen', 'B'), 0x98: ('fadescreenspeed', 'BB'), 0x99: ('setflashlevel', 'H'),
    0x9A: ('animateflash', 'B'), 0x9B: ('messageautoscroll', 'T'), 0x9C: ('dofieldeffect', 'H'),
    0x9D: ('setfieldeffectargument', 'BH'), 0x9E: ('waitfieldeffect', 'H'), 0x9F: ('setrespawn', 'H'),
    0xA0: ('checkplayergender', ''), 0xA1: ('playmoncry', 'HH'), 0xA2: ('setmetatile', 'HHHH'),
    0xA3: ('resetweather', ''), 0xA4: ('setweather', 'H'), 0xA5: ('doweather', ''), 0xA6: ('setstepcallback', 'B'),
    0xA7: ('setmaplayoutindex', 'H'), 0xA8: ('setobjectsubpriority', 'HBBB'), 0xA9: ('resetobjectsubpriority', 'HBB'),
    0xAA: ('createvobject', 'HBHHBB'), 0xAB: ('turnvobject', 'BB'), 0xAC: ('opendoor', 'HH'),
    0xAD: ('closedoor', 'HH'), 0xAE: ('waitdooranim', ''), 0xAF: ('setdooropen', 'HH'), 0xB0: ('setdoorclosed', 'HH'),
    0xB1: ('addelevmenuitem', 'BHHH'), 0xB2: ('showelevmenu', ''), 0xB3: ('checkcoins', 'H'),
    0xB4: ('addcoins', 'H'), 0xB5: ('removecoins', 'H'), 0xB6: ('setwildbattle', 'HBHHBH'),
    0xB7: ('dowildbattle', ''), 0xB8: ('setvaddress', 'W'), 0xB9: ('vgoto', 'W'), 0xBA: ('vcall', 'W'),
    0xBB: ('vgoto_if', 'BW'), 0xBC: ('vcall_if', 'BW'), 0xBD: ('vmessage', 'W'), 0xBE: ('vbuffermessage', 'W'),
    0xBF: ('vbufferstring', 'BW'), 0xC0: ('showcoinsbox', 'BB'), 0xC1: ('hidecoinsbox', ''),
    0xC2: ('updatecoinsbox', ''), 0xC3: ('incrementgamestat', 'B'), 0xC4: ('setescapewarp', 'BBBHH'),
    0xC5: ('waitmoncry', ''), 0xC6: ('bufferboxname', 'BH'), 0xC7: ('textcolor', 'B'), 0xC8: ('nop1(loadhelp)', ''),
    0xC9: ('nop1(unloadhelp)', ''), 0xCA: ('signmsg', ''), 0xCB: ('normalmsg', ''), 0xCC: ('nop1(comparehiddenvar)', ''),
    0xCD: ('setmonmodernfatefulencounter', 'H'), 0xCE: ('checkmonmodernfatefulencounter', 'H'),
    0xCF: ('trywondercardscript', ''), 0xD0: ('setworldmapflag', 'H'), 0xD1: ('warpspinenter', 'BBBHH'),
    0xD2: ('setmonmetlocation', 'HB'), 0xD3: ('moverotatingtileobjects', 'H'), 0xD4: ('turnrotatingtileobjects', ''),
    0xD5: ('initrotatingtilepuzzle', 'H'), 0xD6: ('freerotatingtilepuzzle', ''), 0xD7: ('warpmossdeepgym', 'BBBHH'),
    0xD8: ('selectapproachingtrainer', ''), 0xD9: ('lockfortrainer', ''), 0xDA: ('closebraillemessage', ''),
    0xDB: ('messageinstant', 'T'), 0xDC: ('fadescreenswapbuffers', 'BB'), 0xDD: ('buffertrainerclassname', 'BH'),
    0xDE: ('buffertrainername', 'BH'), 0xDF: ('pokenavcall', 'T'), 0xE0: ('warpwhitefade', 'BBBHH'),
    0xE1: ('buffercontestname', 'BH'), 0xE2: ('bufferitemnameplural', 'BHH'),
    0xE3: ('dynmultichoice', None), 0xE4: ('dynmultipush', 'TH'), 0xE5: ('cmdE5', 'H'), 0xE6: ('cmdE6', 'X'),
    0xE7: ('cmdE7', 'BB'), 0xE8: ('cmdE8', 'BHH'), 0xE9: ('cmdE9', 'B'), 0xEA: ('nop(EA)', ''),
}
SZ = {'B': 1, 'H': 2, 'W': 4, 'P': 4, 'T': 4, 'M': 4, 'S': 4, 'N': 4, 'X': 4}
PTR_KINDS = 'PTMSNX'
STOP = {0x02, 0x03, 0x05, 0x08, 0x0C, 0x0D, 0x24, 0x5E, 0x5F, 0xB9}

# trainerbattle は 1 + 40 バイト（expansion の TrainerBattleParameter をそのまま memcpy する）。
#   +0 flags  +1 localIdA  +2 opponentA(H)  +4 introA  +8 defeatA  +12 scriptA（戦ったあとのスクリプト）
#   +16 localIdB  +18 opponentB(H)  +20 introB  +24 defeatB  +28 scriptB  +32 victory  +36 cannotBattle
#   使わないポインタは 0。trainerbattle のあとの命令（勝ったあとに話しかけたとき）にも続く
TB_LEN = 40
TB_PTRS = {4: 'T', 8: 'T', 12: 'P', 20: 'T', 24: 'T', 28: 'P', 32: 'T', 36: 'T'}

# callnative のあとに引数を置く C の関数（expansion のマクロ）。{関数のアドレス: 引数}
# 中身を見て決めたもの以外は、引数なしとみなす（_native_args で処理の先頭を調べて、読むものは止める）
# Journey の C の関数は 0x0A000000 側（ROM の写し）のアドレスで呼ばれている。
# 'createmon' は expansion の ScrCmd_createmon（side B, slot B, species H, level H, flags W,
# そのあと flags の立っているビットの数だけ H）
NATIVE_ARGS = {
    # v1.0.4 のアドレス（v1.0.1 の表からスクリプトのならびを合わせて対応を取った。かっこの中は v1.0.1）
    0x0A18C459: 2,      # (0x0A1B5579)
    0x0A18CA8D: 1,      # (0x0A1B56ED)
    0x0A18C9FD: 4,      # (0x0A1B797D)
    0x0A192EA9: 1,      # (0x0A1BCBA1)
    0x0A226A21: 2,      # (0x0A251149)
    0x0A18CBF5: 4,      # (0x0A1B7B6D)
    0x0A18CAF5: 2,      # (0x0A1B7A69)
    0x0A22A201: 3,      # (0x0A2584B1)
    0x0A18CA6D: 1,      # (0x0A1B5E59)
    0x0A146241: 4,      # (0x0A168035)
    0x0A192C95: 0,      # (0x0A1C0241)
    0x0A192E95: 0,      # (0x0A1C038D)
    0x0A192EF9: 1,      # (0x0A1BCBF1)
    0x0A22A299: 3,      # (0x0A258589)
    0x0807E191: 1,      # (0x0808A6D1)
    0x08100F95: 1,      # (0x0811D0E5)
    0x0807DBB5: 1,      # (0x08090245)
    0x0822AA39: 2,      # (0x0825AC65)
    0x0A22A95D: 4,      # (0x0A258661)
    # (0x0A2E5859: 2) は v1.0.1 でも たどれない所（文の後ろ）からしか呼ばれていなかった。v1.0.4 では同じ関数が見つからないので外した
    0x0A146325: 2,      # (0x0A168181)
    0x0A225319: 1,      # (0x0A2503A9)
    0x0A22A9F1: 2,      # (0x0A258789)
    0x0A22A55D: 'createmon',   # (0x0A25B4E5)
}

STD_SCRIPTS = (0x2EB26C, 13)       # gStdScripts（callstd の番号の表）
CMD_TABLE = (0x2EA394, 235)        # gScriptCmdTable


def u16(d, o):
    return d[o] | d[o + 1] << 8


def u32(d, o):
    return struct.unpack_from('<I', d, o)[0]


def isp(d, v):
    return R <= v < R + len(d)


def is_code(v):
    """C の関数のアドレス（0x08000000〜、0x0A000000〜 の写しも）"""
    return 0x08000000 <= v < 0x0C000000


class Walker:
    def __init__(self, d):
        self.d = bytes(d)
        self.ins = {}            # 命令の始まり → 長さ
        self.byte_ins = {}       # 命令のバイト → 命令の始まり
        self.ptr = set()         # 本物のポインタの引数の始まり
        self.ptr_bytes = set()
        self.data = set()        # 動き・店の表・マップのスクリプトの表の（ポインタでない）バイト
        self.block_root = {}     # 命令の始まり → たどり始めたスクリプトの場所
        self.origin = {}         # スクリプトの場所 → どこから来たか（最初のもの）
        self.stops = collections.Counter()   # 途中でやめた理由
        self.stop_at = []
        self.natives = collections.Counter()
        self.texts = set()
        self._native_cache = {}
        self.work = []
        self.maybe = []          # loadword の先（文章のことが多いが、スクリプトのこともある）
        self.trusted = {}        # マップからたどれたスクリプトでの命令ごとの数
        self.spec_added = 0

    # ---- 入口 ----
    def push(self, p, why):
        if not isp(self.d, p):
            return
        a = p - R
        if a not in self.origin:
            self.origin[a] = why
            self.work.append(a)

    def seed_maps(self):
        from fr_align import maps
        d = self.d
        for mi, h in enumerate(maps(d)):
            tag = 'map#%d(%X)' % (mi, h)
            ev = u32(d, h + 4) - R
            if 0 <= ev < len(d) - 20:
                nobj, nwarp, ncoord, nbg = d[ev], d[ev + 1], d[ev + 2], d[ev + 3]
                lists = [u32(d, ev + 4 + 4 * k) - R for k in range(4)]
                for kind, l, n, size, off in (('obj', lists[0], nobj, 24, 16), ('coord', lists[2], ncoord, 16, 12),
                                              ('bg', lists[3], nbg, 12, 8)):
                    if not (0 <= l < len(d)):
                        continue
                    for k in range(min(n, 255)):
                        e = l + size * k
                        if e + size > len(d):
                            break
                        if kind == 'bg' and d[e + 5] > 4:
                            continue        # 隠しアイテム・ひみつきち（スクリプトではない）
                        self.push(u32(d, e + off), '%s %s%d' % (tag, kind, k))
            ms = u32(d, h + 8) - R
            if 0 <= ms < len(d) - 5:
                for k in range(16):
                    o = ms + 5 * k
                    t = d[o]
                    if t == 0:
                        self.data.add(o)
                        break
                    if t > 7 or not isp(d, u32(d, o + 1)):
                        break
                    self.data.add(o)
                    p = u32(d, o + 1)
                    self._ptr(o + 1)
                    if t in (2, 4):         # 条件つきの表（変数 H・値 H・スクリプト、変数 0 で終わり）
                        tb = p - R
                        for m in range(64):
                            q = tb + 8 * m
                            if q + 2 > len(d):
                                break
                            if u16(d, q) == 0:
                                self.data.update((q, q + 1))
                                break
                            self.data.update(range(q, q + 4))
                            self._ptr(q + 4)
                            self.push(u32(d, q + 4), '%s mapscript%d table%d' % (tag, t, m))
                    else:
                        self.push(p, '%s mapscript%d' % (tag, t))

    def seed_std(self):
        o, n = STD_SCRIPTS
        for k in range(n):
            self._ptr(o + 4 * k)
            self.push(u32(self.d, o + 4 * k), 'std%d' % k)

    # ---- 印 ----
    def _ptr(self, o):
        self.ptr.add(o)
        self.ptr_bytes.update(range(o, o + 4))

    def _native_args(self, v):
        """callnative の先の関数が、スクリプトから引数を読む数。
        表にないもので、ctx->scriptPtr（r0 の +8）を読むものは None（長さがわからないので止める）"""
        if v in NATIVE_ARGS:
            return NATIVE_ARGS[v]
        if v in self._native_cache:
            return self._native_cache[v]
        a = (v & ~1) & 0x1FFFFFF
        res = 0
        try:
            regs = {0}
            for i in range(24):
                hw = u16(self.d, a + 2 * i)
                if hw & 0xF800 == 0x6800:          # ldr rd, [rn, #imm5*4]
                    rn, imm = (hw >> 3) & 7, ((hw >> 6) & 31) * 4
                    if rn in regs and imm == 8:
                        res = None
                        break
                elif hw & 0xFFC0 == 0x1C00:        # movs rd, rn
                    if (hw >> 3) & 7 in regs:
                        regs.add(hw & 7)
                elif hw & 0xFF00 == 0x4600:        # mov（上のレジスタ）
                    rs, rd = (hw >> 3) & 15, (hw & 7) | ((hw >> 4) & 8)
                    if rs in regs:
                        regs.add(rd)
                elif hw & 0xF800 == 0xF000 or hw & 0xFF80 == 0x4700:   # bl / bx: そこまで
                    break
        except (struct.error, IndexError):
            res = None
        self._native_cache[v] = res
        return res

    def _stop(self, why, a):
        self.stops[why] += 1
        self.stop_at.append((a, why))

    # ---- 1 つの命令を読む ----
    def decode(self, a):
        """(長さ, [(引数の位置, 種類)], 名前) か、読めないときは (None, 理由, None)"""
        d = self.d
        if a >= len(d) - 4:
            return None, 'ROM の外', None
        op = d[a]
        if op not in OPS:
            return None, '知らない命令 %02X' % op, None
        name, fmt = OPS[op]
        args = []
        if op == 0x5C:
            n = 1 + TB_LEN
            for off, k in TB_PTRS.items():
                args.append((a + 1 + off, k))
        elif op == 0xE3:
            cnt = d[a + 11]
            if cnt > 32:
                return None, 'dynmultichoice の数がおかしい', None
            n = 12 + 4 * cnt
            for k in range(cnt):
                args.append((a + 12 + 4 * k, 'T'))
        else:
            n = 1
            for c in fmt:
                if c in PTR_KINDS:
                    args.append((a + n, c))
                n += SZ[c]
        if a + n > len(d):
            return None, 'ROM の外', None
        # 引数のポインタを確かめる（スクリプト・動き・店は ROM の中でないとおかしい）
        for o, k in args:
            v = u32(d, o)
            if k == 'N':
                if not is_code(v):
                    return None, 'ポインタでない引数 %s' % name, None
            elif k in 'PMS' and not isp(d, v) and not (op == 0x5C and v == 0):
                return None, 'ポインタでない引数 %s' % name, None
        if op == 0x23 or op == 0x24:
            v = u32(d, a + 1)
            extra = self._native_args(v)
            if extra == 'createmon':
                extra = 10 + 2 * bin(u32(d, a + 11)).count('1')
            if extra is None:
                return None, 'callnative が引数を読む %X' % v, None
            n += extra
        return n, args, name

    def commit(self, a, n, args, name, root):
        d = self.d
        self.ins[a] = n
        self.block_root[a] = root
        for i in range(a, a + n):
            self.byte_ins[i] = a
        for o, k in args:
            v = u32(d, o)
            if isp(d, v) or (k in 'NX' and is_code(v)):
                self._ptr(o)
            if not isp(d, v):
                continue
            t = v - R
            if k == 'P':
                self.push(v, self.origin.get(root, '') + ' > %X %s' % (a, name))
            elif k == 'T':
                if d[a] == 0x0F and t not in self.ins:
                    self.maybe.append((t, self.origin.get(root, '') + ' > %X loadword' % a))
                else:
                    self.texts.add(t)
            elif k == 'M':
                e = d.find(b'\xfe', t, t + 512)
                if e >= 0:
                    self.data.update(range(t, e + 1))
            elif k == 'S':
                for q in range(t, t + 1024, 2):
                    self.data.update((q, q + 1))
                    if u16(d, q) == 0:
                        break
            elif k == 'N':
                self.natives[v] += 1

    # ---- 1 本の道を読む ----
    def block(self, a, root):
        d = self.d
        for _ in range(4000):
            if a in self.ins:
                return                       # もう読んだ所に合流
            if a in self.byte_ins:
                self._stop('命令の途中に合流', a)
                return
            n, args, name = self.decode(a)
            if n is None:
                self._stop(args, a)
                return
            self.commit(a, n, args, name, root)
            if d[a] in STOP:
                return
            a += n
        self._stop('長すぎる', a)

    def speculative(self, a0, why):
        """マップからたどれないスクリプトの候補 a0 を、全部の道が正しく終わるときだけ加える"""
        d = self.d
        tmp = {}
        todo = [a0]
        while todo:
            a = todo.pop()
            zeros = 0
            for _ in range(600):
                if a in self.ins or a in tmp:
                    break
                if a in self.byte_ins or a in self.ptr_bytes or a in self.data:
                    return False
                n, args, name = self.decode(a)
                if n is None:
                    return False
                if any(i in self.byte_ins or i in self.ptr_bytes or i in self.data for i in range(a, a + n)):
                    return False
                if any(i in self.texts for i in range(a, a + n)):
                    return False            # スクリプトから文章として使われている所
                zeros = zeros + 1 if d[a] in (0, 1) else 0
                if zeros >= 3:
                    return False
                tmp[a] = (n, args, name)
                for o, k in args:
                    if k == 'P' and isp(d, u32(d, o)):
                        todo.append(u32(d, o) - R)
                if d[a] in STOP:
                    break
                a += n
            else:
                return False
            if len(tmp) > 3000:
                return False
        # 文章をスクリプトとまちがえないように:
        #  ・0xBB〜0xEE は英語の文字と同じ値。dynmultichoice/dynmultipush（E3/E4）のほかは、
        #    マップからたどれたスクリプトで 3 回以上使われている命令で、ポインタの引数があり、
        #    文字の範囲の命令が 2 つ続かないときだけ
        #  ・ポインタの引数が 1 つもないものは、とてもよく使われる命令だけで 3 個以上のときだけ
        anchor = False
        letters = 0
        prev_letter = False
        for a in sorted(tmp):
            n, args, name = tmp[a]
            op = d[a]
            lt = 0xBB <= op <= 0xEE and op not in (0xE3, 0xE4)
            if lt:
                if self.trusted.get(op, 0) < 3 or prev_letter:
                    return False
                letters += 1
            prev_letter = lt
            for o, k in args:
                v = u32(d, o)
                if isp(d, v) or (k == 'N' and is_code(v)):
                    anchor = True
        if letters and not anchor:
            return False
        if not anchor and (len(tmp) < 3 or any(self.trusted.get(d[a], 0) < 100 for a in tmp)):
            return False
        # 命令どうしが重ならないこと
        cover = set()
        for a, (n, args, name) in tmp.items():
            r = set(range(a, a + n))
            if cover & r:
                return False
            cover |= r
        if len(tmp) < 2:
            return False
        self.origin.setdefault(a0, why)
        for a, (n, args, name) in sorted(tmp.items()):
            self.commit(a, n, args, name, a0)
        while self.work:                    # commit で見つかったスクリプト
            b = self.work.pop()
            if b not in self.ins:
                self.block(b, b)
        return True

    def seed_pointers(self):
        """ROM の中の 4 バイトそろえのポインタで、スクリプトのある範囲を指すもの
        （C のプログラムから呼ばれるスクリプト・表から使われるスクリプトなど）を、
        きちんと読めるときだけ加える（文章は FF が知らない命令なので、ふつうは途中で外れる）"""
        import numpy as np
        d = self.d
        lo, hi = min(self.ins), max(self.ins)
        a = np.frombuffer(d[:len(d) // 4 * 4], dtype=np.uint32)
        idx = np.nonzero((a >= R + lo) & (a <= R + hi))[0]
        added = 0
        for i in idx.tolist():
            p = 4 * i
            if p in self.byte_ins or p in self.ptr_bytes:
                continue
            t = int(a[i]) - R
            if t in self.ins or t in self.byte_ins or t in self.texts or t in self.data:
                continue
            if self.speculative(t, 'pointer@%X' % p):
                added += 1
        self.spec_added = added

    def seed_maybe(self):
        """loadword の先で、スクリプトとして読めるもの（文章でないもの）を加える"""
        for rnd in range(5):
            m, self.maybe = self.maybe, []
            if not m:
                break
            for t, why in m:
                if t in self.ins:
                    continue
                if not self.speculative(t, why):
                    self.texts.add(t)

    def run(self, spec=True):
        self.seed_maps()
        self.seed_std()
        while self.work:
            a = self.work.pop()
            self.block(a, a)
        self.trusted = collections.Counter(self.d[a] for a in self.ins)
        if spec:
            self.seed_pointers()
            self.seed_maybe()
        self.texts.update(t for t, why in self.maybe)
        return self

    # ---- 結果 ----
    def bad(self):
        """命令のバイト（本物のポインタの引数をのぞく）＋動き・店の表などのデータ"""
        s = set(self.byte_ins) - self.ptr_bytes
        s |= self.data - self.ptr_bytes
        return s

    def root_of(self, o):
        a = self.byte_ins.get(o)
        if a is None:
            return None, None
        return a, self.block_root.get(a)


_cache = {}


def walker(d):
    """d（英語版の ROM）を読んだ Walker（同じ中身なら使い回す）"""
    key = hash(bytes(d))
    if key not in _cache:
        _cache.clear()
        _cache[key] = Walker(d).run()
    return _cache[key]


def bad_slots(d):
    """d（英語版の ROM）で、スクリプトの命令の中のバイトの場所（本物のポインタの引数はのぞく）。
    動きのデータ・店の表・マップのスクリプトの表の種類や変数のバイトも入る"""
    return walker(d).bad()


def ptr_slots(d):
    """スクリプトの中の本物のポインタの引数（4 バイト）の始まりの場所"""
    return set(walker(d).ptr)


def slot_ok(p, bad, ptrs=None):
    """p から 4 バイトをポインタとして書きかえてよいか。
    bad のバイトに 1 つでもかかるとだめ。ptrs をわたすと、本物のポインタの引数と
    ずれて重なるもの（引数の 1〜3 バイトあと・まえから始まる 4 バイト）もだめ"""
    if any(p + i in bad for i in range(4)):
        return False
    if ptrs is not None and p not in ptrs and any(q in ptrs for q in range(p - 3, p + 4) if q != p):
        return False
    return True


def restore(rd, d, bad):
    """仕上げの安全網: rd（書きかえた ROM, bytearray）の bad の場所で英語版とちがうバイトを戻す。
    戻した場所の一覧を返す"""
    fixed = []
    n = min(len(rd), len(d))
    for o in sorted(bad):
        if o < n and rd[o] != d[o]:
            fixed.append((o, rd[o], d[o]))
            rd[o] = d[o]
    return fixed


def describe(w, a):
    """命令 a を文字にする"""
    d = w.d
    op = d[a]
    name, fmt = OPS.get(op, ('?', ''))
    if fmt is None:
        return '%s %s' % (name, d[a + 1:a + w.ins.get(a, 1)].hex())
    out, o = [], a + 1
    for c in fmt:
        if c == 'B':
            out.append('%X' % d[o])
        elif c == 'H':
            out.append('%X' % u16(d, o))
        else:
            out.append('%08X' % u32(d, o))
        o += SZ[c]
    return '%s %s' % (name, ' '.join(out))


def audit(en, jp):
    """英語版 en と日本語版 jp をくらべて、bad の中で変わったバイトを (始まり, 終わり) のまとまりで返す"""
    w = walker(en)
    bad = w.bad()
    diff = sorted(o for o in bad if o < len(jp) and en[o] != jp[o])
    runs = []
    for o in diff:
        if runs and o <= runs[-1][1] + 4:
            runs[-1][1] = o
        else:
            runs.append([o, o])
    return w, runs


def main():
    ROOT = os.path.join(HERE, '..')
    en = open(os.path.join(ROOT, 'roms', 'journey.gba'), 'rb').read()
    jpn = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'work', 'journey_jp.gba')
    jp = open(jpn, 'rb').read()
    w, runs = audit(en, jp)
    print('スクリプト %d 本・命令 %d 個・命令のバイト %d・ポインタの引数 %d・データのバイト %d' % (
        len(w.origin), len(w.ins), len(w.byte_ins), len(w.ptr), len(w.data)))
    print('途中でやめた所:', dict(w.stops.most_common(12)))
    print('こわれた所 %d' % len(runs))
    for s, e in runs:
        a, r = w.root_of(s)
        print('%07X-%07X  英 %s  日 %s' % (s, e, en[s:e + 1].hex(' '), jp[s:e + 1].hex(' ')))
        if e - s == 3:
            print('    4 バイトの値 %08X → %08X（ポインタとして書きかえられた）' % (u32(en, s), u32(jp, s)))
        if a is not None:
            print('    命令 %07X %s  / スクリプト %07X（%s）' % (a, describe(w, a), r, w.origin.get(r, '')))
        else:
            print('    データ（動き・店の表・マップのスクリプトの表）')


if __name__ == '__main__':
    main()
