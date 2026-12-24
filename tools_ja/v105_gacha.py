"""v1.0.5 の ゲームコーナー（タマムシ）の くじ（ガチャ）と けいひんの こうかんじょを v1.0.4 の日本語版に足す（v105_gacha）

  build.py から  v105_gacha.patch(r, enc, alloc_raw, tw)  で呼ぶ（v105_code のあと）。
  v1.0.5（roms/journey_v105.gba）の逆アセンブル・スクリプト・表を読んで、同じ動きにした。組み立てには v1.0.5 の ROM は使わない。
  書きかえる所は、どれも v1.0.4 の英語版（r.src）の中身を確かめてから書く。新しい文の訳は tr/manual_v105_gacha.txt。

  1. くじ（ガチャ）：4 だいの くじの台（マップ 311 の看板 31〜34、(16〜13,11)、0x8004 = 4〜1）
     v1.0.4：ハネッコ ふつう 80・ゴマゾウ 60・ヒメグマ 21・キレイハナ 40 しゅるい、50／250／1000／4500 コイン、
             バッジ 7 こ は キレイハナ だけ
     v1.0.5：あか（ハネッコ）パラドックス 20・あお（ゴマゾウ）ウルトラビースト 10・きいろ（ヒメグマ）まぼろし 22・
             むらさき（キレイハナ）でんせつ 69 しゅるい（v1.0.5 0xF4D550 の表、重みは どれも 10）、
             あか・あお 2500、きいろ・むらさき 4500 コイン、4 だい とも バッジ 7 こ（スクリプトの 0x419C2D）
     v1.0.4 の くじの プログラム（special 0x284 = 0x817F3DC）は、ポケモンの表を 0x7A6964（{表, 数} × 4）から、
     ねだんを 0x7A6984（だい 2〜4 の u16 × 3。だい 1 は プログラムの中の 50）から読む。
       0x17F414（あたらしい ポケモンの でやすさ）：r4 = だい - 2、r4 <= 2 なら ねだん = 表[r4]、ちがえば 50
       0x17F4F0（かけを かえる）：r2 = だい - 2、r2 <= 2 なら 表[r2]、ちがえば「かけ > 49」と 数 80（だい 1）
     → 表を v1.0.5 の 4 つにかえ、ねだんの表を 4 こ（だい - 1 で引く）にして、上の 2 か所を「だい - 1、<= 3」にする
       （だい 1 も表を通る。v1.0.5 の 0x1A8E8A・0x1A909E と同じ ねだん・数になる）
  2. けいひんの こうかんじょ（マップ 311 の人 7、(13,15)）
     v1.0.4：わざマシン 29 こ だけ（special 0x29C〜0x29E、一覧の数 0x1D は プログラムの中）
     v1.0.5：「わざマシン」「フォルムの どうぐ」「プレートと メモリ」を えらぶ（0x8005 = 0〜2）。わざマシン 37 こ（0xFBC8E0）・
             フォルムの どうぐ 23 こ（0xFBA328）・プレートと メモリ 34 こ（0xFBC974）。わざマシンは もっていると かえない
             （special 0x29D 一覧・0x29E えらんだ・0x29F もっているか・0x2A0 コイン。スクリプトは 0x419F9E）
     → スクリプトを v1.0.5 と同じ ながれで書きなおし、一覧・えらんだ・もっているか・コインを C で書いて callnative で呼ぶ
       （一覧の画面は v1.0.4 と同じ 0x82283D0。わざマシンは わざの名前、ほかは 道具の名前を出す。v1.0.5 も同じ）
"""
import os, re, struct, subprocess, tempfile

R = 0x08000000
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')

USED = {'code': 0, 'data': 0}


def _tr():
    if not hasattr(_tr, 'd'):
        lines = open(os.path.join(ROOT, 'tr', 'manual_v105_gacha.txt'), encoding='utf-8').read().split('\n')
        _tr.d = {l[3:]: lines[i + 1] for i, l in enumerate(lines) if l.startswith('@@ ')}
    return _tr.d


def text(tw, enc, en):
    b = enc(_tr()[en])
    USED['data'] += len(b) + 1
    return tw.alloc(b)


def u16(d, o):
    return struct.unpack_from('<H', d, o)[0]


def u32(d, o):
    return struct.unpack_from('<I', d, o)[0]


def put(r, off, new, old):
    """v1.0.4 の英語版（r.src）と いまの中身（r.d）が old のときだけ new を書く"""
    assert len(new) == len(old), hex(off)
    if bytes(r.src[off:off + len(old)]) != old:
        raise SystemExit('v105_gacha: %07X が v1.0.4 の中身でない（%s、予定 %s）' % (off, r.src[off:off + len(old)].hex(), old.hex()))
    r.put(off, new, old)


def put_ptr(r, off, new, old):
    """ポインタ（4 バイト）を書く。英語版（r.src）が old であることを確かめる（r.d は日本語化で付けかえてあってもよい）"""
    if u32(r.src, off) != old:
        raise SystemExit('v105_gacha: %07X が v1.0.4 の中身でない（%08X、予定 %08X）' % (off, u32(r.src, off), old))
    r.put(off, struct.pack('<I', new))


def thumb(r, off, old, new):
    """Thumb の命令（2 バイト）を 1 つ書きかえる"""
    put(r, off, struct.pack('<H', new), struct.pack('<H', old))


# ---------------------------------------------------------------- スクリプトを組み立てる（ラベルつき）
class S:
    """スクリプトのバイトを並べる。('L', 名前) はラベル、('P', 名前) はラベルへのポインタ（4 バイト）"""
    def __init__(self):
        self.parts = []

    def __call__(self, *xs):
        for x in xs:
            self.parts.append(x)
        return self

    def label(self, n):
        self.parts.append(('L', n))

    def ref(self, n):
        self.parts.append(('P', n))

    def build(self, base):
        pos, lab = 0, {}
        for p in self.parts:
            if isinstance(p, tuple):
                if p[0] == 'L':
                    lab[p[1]] = pos
                else:
                    pos += 4
            else:
                pos += len(p)
        out = b''
        for p in self.parts:
            if isinstance(p, tuple):
                if p[0] == 'P':
                    out += struct.pack('<I', R + base + lab[p[1]])
            else:
                out += p
        return out


def place_script(r, alloc_raw, tw, s):
    size = len(s.build(0x1000000))
    o = alloc_raw(tw, b'\x00' * size)
    b = s.build(o)
    assert len(b) == size
    r.put(o, b)
    USED['data'] += size
    return o


def H(v): return struct.pack('<H', v)
def W(v): return struct.pack('<I', v)


lock, lockall, faceplayer, release, releaseall, end, ret = b'\x6a', b'\x69', b'\x5a', b'\x6c', b'\x6b', b'\x02', b'\x03'
waitmessage, waitstate, waitfanfare = b'\x66', b'\x27', b'\x32'
updatecoinsbox, hidecoinsbox = b'\xc2', b'\xc1'
EQ, LT = 1, 0
VAR_RESULT = 0x800D


def setvar(v, x): return b'\x16' + H(v) + H(x)
def addvar(v, x): return b'\x17' + H(v) + H(x)
def copyvar(v, x): return b'\x19' + H(v) + H(x)
def compare(v, x): return b'\x21' + H(v) + H(x)
def checkflag(f): return b'\x2b' + H(f)
def checkitem(i, n): return b'\x47' + H(i) + H(n)
def checkitemspace(i, n): return b'\x46' + H(i) + H(n)
def special(n): return b'\x25' + H(n)
def callstd(n): return b'\x09' + bytes([n])
def playse(n): return b'\x2f' + H(n)
def showcoinsbox(x, y): return b'\xc0' + bytes([x, y])
def native(fn): return b'\x23' + W(fn)
def loadword0(p): return b'\x0f\x00' + W(p)          # p は ROM のアドレス（0x08…）
def message(p): return b'\x67' + W(p)


def goto(s, n): s(b'\x05'); s.ref(n)
def call(s, n): s(b'\x04'); s.ref(n)
def goto_if(s, c, n): s(b'\x06' + bytes([c])); s.ref(n)
def call_if(s, c, n): s(b'\x07' + bytes([c])); s.ref(n)


# ---------------------------------------------------------------- C のプログラムを置く
def compile_c(src):
    """C（clang、Thumb・armv4t）を アセンブリにする。.text だけ（定数の表・文字列は使わない）"""
    with tempfile.TemporaryDirectory() as t:
        c, s = os.path.join(t, 'a.c'), os.path.join(t, 'a.s')
        open(c, 'w').write(src)
        subprocess.run(['clang', '--target=armv4t-none-eabi', '-mthumb', '-Os', '-ffreestanding', '-fno-builtin',
                        '-fomit-frame-pointer', '-fno-jump-tables', '-fno-unwind-tables', '-fno-asynchronous-unwind-tables',
                        '-Wall', '-Werror', '-S', c, '-o', s], check=True)
        out = []
        for l in open(s).read().split('\n'):
            st = l.strip()
            if st.startswith('.section'):
                assert '.note.GNU-stack' in st, st        # .rodata などが出たら使えない
                continue
            if st.startswith(('.eabi_attribute', '.file', '.ident', '.addrsig', '.cpu', '.fpu')):
                continue
            out.append(l)
        return '\n'.join(out)


def symbols(src, off):
    """r.add_code と同じ形で off に置いたときの 関数の名前 → ROM オフセット（と、できたバイト）"""
    with tempfile.TemporaryDirectory() as t:
        s, o, e, b = (os.path.join(t, n) for n in ('a.s', 'a.o', 'a.elf', 'a.bin'))
        open(s, 'w').write('.syntax unified\n.thumb\n.text\n' + src + '\n')
        subprocess.run(['clang', '--target=armv4t-none-eabi', '-mthumb', '-c', s, '-o', o], check=True)
        subprocess.run(['ld.lld', '-Ttext=0x%X' % (R + off), '-e', '0', o, '-o', e], check=True, stderr=subprocess.DEVNULL)
        subprocess.run(['llvm-objcopy', '-O', 'binary', '-j', '.text', e, b], check=True)
        nm = subprocess.run(['llvm-nm', e], capture_output=True, text=True, check=True).stdout
        syms = {}
        for line in nm.split('\n'):
            m = re.match(r'([0-9a-f]+) T (\w+)$', line.strip())
            if m:
                syms[m.group(2)] = int(m.group(1), 16) - R
        return syms, open(b, 'rb').read()


def place_c(r, csrc):
    asm = compile_c(csrc)
    off = r.add_code(asm)
    syms, b = symbols(asm, off)
    assert bytes(r.d[off:off + len(b)]) == b
    USED['code'] += len(b)
    return syms


# ================================================================ 1. くじ（ガチャ）
GACHA_POOLS = 0x7A6964       # {u32 表, u32 数} × 4（0x7A6920 + 0x44。0x17F254・0x17F8D0・0x17F758 が使う）
GACHA_PRICES = 0x7A6984      # u16 × 3（だい 2〜4）+ 0（0x7A6920 + 0x64。0x17F4E8・0x17F754 が使う）
# v1.0.5 の 4 つの表（v1.0.5 0xF4D550 → 0xF4E1E8・0xF4E1C0・0xF4E168・0xF4E054。{u16 ポケモン, u16 重み}、重みは どれも 10）
POOLS_V105 = [
    # あか（ハネッコ）：パラドックス 20
    [1376, 1377, 1378, 1379, 1380, 1381, 1382, 1383, 1384, 1385, 1386, 1387, 1398, 1399, 1406, 1407, 1427, 1428, 1429, 1430],
    # あお（ゴマゾウ）：ウルトラビースト 10
    [793, 794, 795, 796, 797, 798, 799, 803, 805, 806],
    # きいろ（ヒメグマ）：まぼろし 22
    [151, 251, 385, 386, 489, 490, 491, 492, 493, 494, 647, 648, 649, 719, 720, 721, 801, 802, 807, 808, 893, 1434],
    # むらさき（キレイハナ）：でんせつ 69
    [144, 982, 145, 983, 146, 984, 150, 243, 244, 245, 249, 250, 377, 378, 379, 380, 381, 382, 383, 384, 480, 481, 482,
     483, 484, 485, 486, 487, 488, 638, 639, 640, 641, 642, 643, 644, 645, 646, 716, 717, 718, 772, 785, 786, 787, 788,
     789, 800, 888, 889, 890, 891, 894, 895, 896, 897, 898, 905, 1394, 1395, 1396, 1397, 1400, 1401, 1416, 1413, 1414,
     1415, 1431],
]
PRICES_V105 = (2500, 2500, 4500, 4500)
# 看板（マップ 311 の bg の表 0x1280A34、1 件 12 バイト、+8 が スクリプト）：だい → (看板の番号, v1.0.4 の スクリプト)
GACHA_BG = 0x1280A34
GACHA_MACHINES = {1: (34, 0x3B657E), 2: (33, 0x3B6649), 3: (32, 0x3B6666), 4: (31, 0x3B6683)}
GACHA_CALL = 0x3B659B        # special 0x284 を呼んで、けっかの文を出す所（return で もどる）
NO_COIN_CASE = 0x3B7401      # 「コインケースが ないと あそべない」releaseall end
BADGE_ADD = 0x3B8850         # addvar 0x8005 1; return
BADGE_SORRY = 0x3B8856       # 「バッジ 7こ の トレーナー だけ」releaseall end
IGNORE_BADGES = 0x08195EAD   # バッジを みないルールか（0 なら みない。v1.0.4 の だい 4 の スクリプトと同じ）
INFO_TEXT = 0x3B71D4         # くじの せつめいの人（人 21）の loadword の文
HELP_TEXT = 0x3B946A         # あんないの人の「くじ」の loadword の文


def patch_gacha(r, enc, alloc_raw, tw):
    n = 0
    # --- ポケモンの表
    old = r.src[GACHA_POOLS:GACHA_POOLS + 32]
    assert [u32(old, 8 * k + 4) for k in range(4)] == [80, 60, 21, 40]
    tbl = b''
    for pool in POOLS_V105:
        p = alloc_raw(tw, b''.join(struct.pack('<HH', sp, 10) for sp in pool))
        USED['data'] += 4 * len(pool)
        tbl += struct.pack('<II', R + p, len(pool))
    put(r, GACHA_POOLS, tbl, old)
    # --- ねだん（だい - 1 で引く 4 こ。うしろの 0 の 2 バイトは どこも読まない）
    put(r, GACHA_PRICES, struct.pack('<4H', *PRICES_V105), struct.pack('<4H', 250, 1000, 4500, 0))
    # --- ねだんを引く所：「だい - 2、<= 2」→「だい - 1、<= 3」
    thumb(r, 0x17F42E, 0x3C02, 0x3C01)     # subs r4, #2 → #1
    thumb(r, 0x17F444, 0x2C02, 0x2C03)     # cmp r4, #2 → #3
    thumb(r, 0x17F67A, 0x1E8A, 0x1E4A)     # subs r2, r1, #2 → #1
    thumb(r, 0x17F682, 0x2A02, 0x2A03)     # cmp r2, #2 → #3
    n += 6

    # --- 看板のスクリプト：4 だい とも バッジ 7 こ（v1.0.5 の 0x419C2D と同じ）
    sub = S()
    sub(native(IGNORE_BADGES), compare(VAR_RESULT, 0))
    goto_if(sub, EQ, 'ret')
    sub(setvar(0x8005, 0))
    for k in range(8):
        sub(checkflag(0x820 + k), b'\x07\x01' + W(R + BADGE_ADD))
    sub(compare(0x8005, 7), b'\x06' + bytes([LT]) + W(R + BADGE_SORRY))
    sub.label('ret')
    sub(ret)
    badge = place_script(r, alloc_raw, tw, sub)
    for m, (bg, old_s) in GACHA_MACHINES.items():
        s = S()
        s(lockall, b'\x04' + W(R + badge), checkitem(0x2CE, 1), compare(VAR_RESULT, 0),
          b'\x06' + bytes([EQ]) + W(R + NO_COIN_CASE), setvar(0x8004, m), b'\x04' + W(R + GACHA_CALL), releaseall, end)
        o = place_script(r, alloc_raw, tw, s)
        put_ptr(r, GACHA_BG + 12 * bg + 8, R + o, R + old_s)
        n += 1

    # --- せつめいの文
    for at, en in ((INFO_TEXT, 'Each machine has its own prizes.\\nAll four require {FC 01 04}{FC 03 05}seven gym badges'
                                '{FC 1D}.\\pRed (Hoppip) has Paradox Pokémon.\\nBlue (Phanpy) has Ultra Beasts.\\pYellow '
                                '(Teddiursa) has Mythicals.\\nPurple (Bellossom) has Legendaries.\\pPrizes arrive at a level '
                                'close to\\nyour team’s highest.\\pYour bet and POKéDEX affect the\\nchance of getting a new '
                                'Pokémon.'),
                   (HELP_TEXT, 'Pick a wager with {F8 0C}, then\\npress {F8 00} to draw a prize.\\pEvery draw wins you a '
                               'Pokémon,\\nthough you may get duplicates.\\pA higher bet improves your odds\\nof pulling a '
                               'brand-new species.\\pRed (Hoppip) has 20 Paradox.\\nBlue (Phanpy) has 10 Ultra Beasts.'
                               '\\pYellow (Teddiursa) has 22 Mythicals.\\nPurple (Bellossom) has 69 Legendaries.\\pPokémon '
                               'arrive near your team’s\\nhighest level.\\pCosts: Red & Blue 2,500 Coins,\\nYellow & Purple '
                               '4,500 Coins.\\pAll four unlock after {FC 01 04}{FC 03 05}seven Gym\\nBadges{FC 1D}.')):
        old_p = {INFO_TEXT: 0x3B7678, HELP_TEXT: 0x3B9486}[at]
        put_ptr(r, at, R + text(tw, enc, en), R + old_p)
        n += 1
    # --- くじの画面の「あたらしい ポケモン: 100パーセント」がまどから はみ出す（「1」までしか出ない）ので みじかくする
    t = R + text(tw, enc, 'NEW POKéMON : {FD 02}%')
    for o in NEW_MON_LITS:
        put_ptr(r, o, t, R + NEW_MON_TEXT)
        n += 1
    return n


NEW_MON_TEXT = 0x7A6520      # NEW POKéMON : {FD 02}%（くじの画面の右の まど。{FD 02} は 3 けた）
NEW_MON_LITS = (0x17ED3C, 0x17EDE4)


# ================================================================ 2. けいひんの こうかんじょ
# v1.0.5 の けいひん（{u16 道具, u16 コイン}）。道具の番号は v1.0.4 の日本語版と同じ（わざマシン197〜226 は 984〜1013）
PRIZE_TMS = [(589, 2500), (593, 2000), (594, 4000), (605, 4000), (616, 4000), (604, 3500), (611, 4000), (617, 3500),
             (623, 2500), (676, 3000), (879, 3500), (880, 3000), (888, 3500), (891, 2000), (895, 4000), (896, 3500),
             (901, 3000), (903, 3500), (906, 3500), (908, 4000), (910, 3500), (911, 4000), (916, 2500), (919, 4500),
             (920, 3000), (922, 3500), (931, 4000), (933, 4500), (935, 4500), (945, 4000), (689, 2500), (985, 3500),
             (986, 3500), (987, 4000), (995, 4000), (996, 4000), (1003, 4500)]
PRIZE_FORMS = [(743, 1000), (695, 1000), (696, 1000), (697, 1000), (698, 1000), (699, 1000), (700, 1000), (701, 1000),
               (702, 1000), (792, 1000), (794, 1000), (793, 1000), (288, 1000), (289, 1000), (290, 1000), (291, 1000),
               (804, 1000), (805, 1000), (803, 1000), (267, 1000), (268, 1000), (269, 1000), (270, 1000)]
PRIZE_PLATES = [(i, 500) for i in range(250, 267)] + [(i, 500) for i in range(271, 288)]
assert (len(PRIZE_TMS), len(PRIZE_FORMS), len(PRIZE_PLATES)) == (37, 23, 34)

PRIZE_NPC = 0x1280854        # マップ 311 の人 7（けいひんの こうかんじょ）の スクリプト（人の表 0x128079C + 24×7 + 16）
PRIZE_NPC_OLD = 0x3B69C3
# v1.0.4 の スクリプトの中の文（日本語化で付けかえた先を そのまま使う）
T_WELCOME = 0x3B69C5 + 2     # Welcome. You can exchange your coins for prizes here.
T_WHICH = 0x3B6A17 + 1       # Which prize would you like?（message）
T_SECTION = 0x3B6A43 + 1     # Which prize section would you like to browse?（message）
T_EXIT = 0x3B6A49 + 20       # dynmultichoice の 3 つめ「Exit」
T_CHOICE_TM = 0x3B6B00 + 2   # So your choice is\nthe {FD 02} {FD 03}?
T_HERE = 0x3B6B41 + 2        # Here you go!
T_NOCOINS = 0x3B6F7E + 2     # You don’t have enough coins.
T_BYE = 0x3B6FC9 + 2         # Oh, is that so? You need to save some coins before coming back here.
BAG_FULL = 0x3EA355          # バッグが いっぱい（call）
GIVE_ITEM = 0x0A18CBF5       # callnative（var 0x8004, 1）：道具を わたす（v1.0.4 の スクリプト 0x3B6B33 と同じ）
AFTER_GIVE = 0x0A18CA8D      # callnative（v1.0.4 の 0x3B6B49 と同じ）
SPECIAL_TM_NAME = 0x19E      # {FD 03} に わざの名前

# v1.0.4 の RAM（special の変数の表 0x2EA740）と 関数
C_SRC = r'''
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
#define VAR(a) (*(volatile u16 *)(a))
#define V8004 VAR(0x02004842)
#define V8005 VAR(0x02004840)
#define V8006 VAR(0x0200483E)
#define V8008 VAR(0x0200483A)
#define VRES  VAR(0x02004832)
#define STR_VAR_1 ((u8 *)0x0203BF54)
#define F(ret, a, ...) ((ret (*)(__VA_ARGS__))(a))
#define AllocList    F(void *, 0x081AA565, u32, const void *)
#define AllocStr     F(void *, 0x081AA50D, u32, const void *)
#define Free         F(void, 0x081AA60D, void *)
#define StringLength F(u16, 0x0823F9BD, const u8 *)
#define StringCopy   F(u8 *, 0x0823F939, u8 *, const u8 *)
#define ItemToMove   F(u16, 0x0825E1A1, u32)
#define GetItemName  F(const u8 *, 0x0818B1A5, u32)
#define ShowList     F(u32, 0x082283D1, u32, u32, u32, void *, u32, u32, u32, u32)
#define ScriptStop   F(void, 0x082271C1, void)
#define GetCoins     F(u16, 0x08101AF9, void)
#define RemoveCoins  F(u32, 0x08101B91, u32)
#define BagHas       F(u32, 0x0818A20D, u32, u32)
#define PCHas        F(u32, 0x0818A5DD, u32, u32)
#define MOVES        ((const u8 *const *)MOVES_ADDR)      /* gMovesInfo（0x40 バイトずつ、+0 が名前） */
#define MAX_MOVE     0x3B5
#define FILE_STR     ((const void *)FILE_ADDR)
#define CANCEL_STR   ((const u8 *)CANCEL_ADDR)
/* gItemsInfo の +0x1E（ポケット）。表は v105_save が のばして付けかえるので、special 0x19E の定数（0x8166864）を そのとき読む */
#define ITEM_POCKET(i) ((*(const u8 *const *)0x08166864)[0x30 * ((i) <= 1013 ? (i) : 0) + 2] >> 3)
struct Prize { u16 item, coins; };
struct Sec { const struct Prize *t; u32 n; };
#define SECS ((const struct Sec *)SECS_ADDR)
struct ListItem { u8 *name; u32 id; };

static const struct Sec *sec(void) { u32 s = V8005; return &SECS[s < 3 ? s : 0]; }

static const u8 *prize_name(u32 s, u32 item)
{
    if (s == 0) {
        u32 m = ItemToMove(item);
        if (m && m <= MAX_MOVE)
            return MOVES[m * 16];
    }
    return GetItemName(item);
}

static u8 *dup(const u8 *s)
{
    u8 *b = AllocStr(StringLength(s) + 1, FILE_STR);
    if (b)
        StringCopy(b, s);
    return b;
}

void PrizeList(void *ctx)
{
    const struct Sec *c = sec();
    u32 n = c->n, i, init = V8006;
    struct ListItem *it;
    if (init > n)
        init = 0;
    it = AllocList((n + 1) * 8, FILE_STR);
    VRES = 0;
    if (!it)
        return;
    for (i = 0; i <= n; i++) {
        u8 *b = dup(i < n ? prize_name(V8005, c->t[i].item) : CANCEL_STR);
        if (!b) {
            while (i--)
                Free(it[i].name);
            Free(it);
            return;
        }
        it[i].name = b;
        it[i].id = i < n ? i + 1 : 0;
    }
    if (ShowList(1, 1, n + 1, it, 0, 5, init, 5))
        ScriptStop();
}

void PrizeSelect(void *ctx)
{
    const struct Sec *c = sec();
    u32 idx = (u32)VRES - 1;
    if (idx >= c->n) {
        VRES = 0;
        return;
    }
    V8008 = idx;
    V8006 = idx;
    V8004 = c->t[idx].item;
    StringCopy(STR_VAR_1, GetItemName(c->t[idx].item));
    VRES = 1;
}

void PrizeOwned(void *ctx)
{
    u32 item = V8004;
    VRES = (BagHas(item, 1) || PCHas(item, 1)) ? 1 : 0;
}

void PrizeCoins(void *ctx)
{
    const struct Sec *c = sec();
    u32 idx = V8008, p, item;
    VRES = 0;
    if (idx >= c->n)
        return;
    item = c->t[idx].item;
    /* v1.0.5 の 0x2A0 と同じ：わざマシンと だいじなもの（ポケット 4）は もっていたら かえない（コインが たりない あつかい） */
    if ((V8005 == 0 || ITEM_POCKET(item) == 4) && (BagHas(item, 1) || PCHas(item, 1)))
        return;
    p = c->t[idx].coins;
    if (GetCoins() >= p) {
        RemoveCoins(p);
        VRES = 1;
    }
}
'''


PRIZE_BASE = 0x982970       # v1.0.4 の けいひんの表の頭（+0x1C もどる・+0x24〜0x2F 色など・+0x30〜 {道具, コイン} × 29）
PANEL_HOOK = 0x1C1B38        # 一覧の 右の まど（0x81C1AEC、一覧の しゅるい 5 の うごいたとき）の「表 + 0x30 + 4×番号」を読む所
PANEL_CMPS = (0x1C1B34, 0x1C1C94)   # cmp r5, #0x1C（番号 <= 28）


def patch_prizes(r, enc, alloc_raw, tw):
    n = 0
    # --- 表（それぞれ v1.0.4 の表の頭 0x30 バイトを前につけた形。右の まどは 頭 + 0x24〜0x2F も読む）
    head = bytes(r.d[PRIZE_BASE:PRIZE_BASE + 0x30])
    assert r.src[PRIZE_BASE + 0x1C:PRIZE_BASE + 0x21] == bytes.fromhex('bcd5d7dfff')      # 「Back」
    secs = b''
    for t in (PRIZE_TMS, PRIZE_FORMS, PRIZE_PLATES):
        b = head + b''.join(struct.pack('<HH', *e) for e in t)
        p = alloc_raw(tw, b)
        USED['data'] += len(b)
        secs += struct.pack('<II', R + p + 0x30, len(t))
    secs_at = alloc_raw(tw, secs)
    USED['data'] += len(secs)
    # --- 右の まど：0x8005 の売り場の表を読む（番号が 数 以上なら「もどる」の所 0x81C1BFC へ）
    for o in PANEL_CMPS:
        thumb(r, o, 0x2D1C, 0x2DFF)          # cmp r5, #0x1C → #0xFF（本当の確かめは下のフック）
    stub = '''
        ldr r3, =0x02004840
        ldrh r3, [r3]
        cmp r3, #2
        bls 1f
        movs r3, #0
    1:
        lsls r3, r3, #3
        ldr r6, =0x%X
        adds r3, r6, r3
        ldr r6, [r3]
        ldr r3, [r3, #4]
        cmp r5, r3
        bhs 2f
        subs r6, #0x30
        lsls r5, r5, #2
        adds r3, r6, r5
        ldrh r3, [r3, #0x30]
        ldr r1, =0x%X
        bx r1
    2:
        ldr r1, =0x%X
        bx r1
        .ltorg
    ''' % (R + secs_at, R + PANEL_HOOK + 8 + 1, R + 0x1C1BFC + 1)
    f = r.add_code(stub)
    from asm import assemble
    USED['code'] += len(assemble(stub, f))
    old = bytes.fromhex('594ead0073191b8e')       # ldr r6,=0x8982970; lsls r5,#2; adds r3,r6,r5; ldrh r3,[r3,#0x30]
    put(r, PANEL_HOOK, struct.pack('<HHI', 0x4B00, 0x4718, R + f + 1), old)
    n += 3
    # v1.0.4 の 一覧（special 0x29C = 0x81C1CBC）の 定数：もどるの文（0x8982970 + 0x1C）・わざの表・ファイル名
    assert u32(r.src, 0x166864) == 0x088C8540           # special 0x19E の gItemsInfo + 0x1C（C の中で読む）
    assert u32(r.src, 0x1C1DF8) == 0x08982970 and u32(r.src, 0x1C1DFC) == 0x0896F6C0 and u32(r.src, 0x1C1DF0) == 0x084B5C70
    moves = u32(r.d, 0x1C1DFC)
    src = (C_SRC.replace('SECS_ADDR', '0x%X' % (R + secs_at)).replace('MOVES_ADDR', '0x%X' % moves)
           .replace('FILE_ADDR', '0x%X' % u32(r.d, 0x1C1DF0)).replace('CANCEL_ADDR', '0x%X' % (u32(r.d, 0x1C1DF8) + 0x1C)))
    fn = place_c(r, src)
    L, SEL, OWN, COINS = (R + fn[k] + 1 for k in ('PrizeList', 'PrizeSelect', 'PrizeOwned', 'PrizeCoins'))

    # --- 文
    cur = lambda o: u32(r.d, o)          # v1.0.4 の スクリプトの中の文（日本語化で付けかえた先）
    t_tms, t_forms, t_plates = (R + text(tw, enc, e) for e in ('TMs', 'Form Items', 'Plates & Memories'))
    t_choice = R + text(tw, enc, 'So your choice is\\n{FD 02}?')
    t_owned = R + text(tw, enc, 'You already own\\nthe {FD 02} {FD 03}!')

    # --- スクリプト（v1.0.5 の 0x419F9E と同じ ながれ）
    s = S()
    s(lock, faceplayer, loadword0(cur(T_WELCOME)), callstd(4), checkitem(0x2CE, 1), compare(VAR_RESULT, 1))
    goto_if(s, EQ, 'start')
    s(release, end)
    s.label('start')
    s(setvar(0x4001, 0), setvar(0x8005, 0), setvar(0x8006, 0), showcoinsbox(1, 1))
    s.label('section')
    s(message(cur(T_SECTION)), waitmessage)
    # dynmultichoice：v1.0.5 と同じ（左 0x10 → 日本語の名前に合わせて 0x12、4 こ）
    s(b'\xe3' + bytes([0x12, 0, 0, 0, 0, 4, 0, 0, 0, 6, 4]) + W(t_tms) + W(t_forms) + W(t_plates) + W(cur(T_EXIT)))
    s(copyvar(0x8000, VAR_RESULT))
    for k in range(3):
        s(compare(0x8000, k))
        goto_if(s, EQ, 'sec%d' % k)
    goto(s, 'bye')
    for k in range(3):
        s.label('sec%d' % k)
        s(setvar(0x8005, k), setvar(0x8006, 0))
        goto(s, 'which')
    s.label('which')
    s(message(cur(T_WHICH)), waitmessage)
    s(native(L), waitstate, compare(VAR_RESULT, 0))
    goto_if(s, EQ, 'section')
    s(compare(VAR_RESULT, 0x7F))
    goto_if(s, EQ, 'section')
    s(native(SEL), compare(VAR_RESULT, 0))
    goto_if(s, EQ, 'section')
    s(compare(0x8005, 0))
    goto_if(s, EQ, 'tm')
    s(loadword0(t_choice), callstd(5))
    goto(s, 'confirm')
    s.label('tm')
    s(special(SPECIAL_TM_NAME), native(OWN), compare(VAR_RESULT, 1))
    goto_if(s, EQ, 'owned')
    s(loadword0(cur(T_CHOICE_TM)), callstd(5))
    s.label('confirm')
    s(compare(VAR_RESULT, 0))
    goto_if(s, EQ, 'which')
    s(checkitemspace(0x8004, 1), compare(VAR_RESULT, 0))
    goto_if(s, EQ, 'full')
    s(native(COINS), compare(VAR_RESULT, 0))
    goto_if(s, EQ, 'nocoins')
    s(native(GIVE_ITEM) + H(0x8004) + H(1), updatecoinsbox, playse(0x5F), waitfanfare,
      loadword0(cur(T_HERE)), callstd(4), native(AFTER_GIVE))
    goto(s, 'which')
    s.label('owned')
    s(loadword0(t_owned), callstd(4))
    goto(s, 'which')
    s.label('full')
    s(b'\x04' + W(R + BAG_FULL))
    goto(s, 'which')
    s.label('nocoins')
    s(loadword0(cur(T_NOCOINS)), callstd(4))
    goto(s, 'which')
    s.label('bye')
    s(loadword0(cur(T_BYE)), callstd(4), hidecoinsbox, release, end)
    o = place_script(r, alloc_raw, tw, s)
    put_ptr(r, PRIZE_NPC, R + o, R + PRIZE_NPC_OLD)
    n += 1
    return n


# ================================================================ まとめ
def patch(r, enc, alloc_raw, tw):
    n = patch_gacha(r, enc, alloc_raw, tw)
    n += patch_prizes(r, enc, alloc_raw, tw)
    print('  v105_gacha: プログラム %d バイト、データ %d バイト' % (USED['code'], USED['data']))
    return n
