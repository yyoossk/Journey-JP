# roms/journey_v104.gba（Journey v1.0.4）から日本語化した ROM（work/journey_jp.gba）を作る
#   python3 -I tools_ja/build.py
#   JP_SKIP=名前,名前,…  … まだ v1.0.4 に移しかえていない部分をとばす（とばした所は【JP_SKIP】と表示）。
#                          名前は main() の step() の名前（モジュール名など）。知らない名前を書くと一覧を出す
# あき領域の使い方（Journey v1.0.4 の使用領域は 0x1FF03DC まで。0x1FF03BC〜0x1FF03DC はさわらない）
#   0x1FF0400〜0x1FFFFFF：追加のプログラム（約 63KB）
#   0x11E47A8〜0x1235FB7：日本語の文章などのデータ（約 326KB）。Journey のトレーナーのスライドの表
#     （v1.0.4 では全部 0）で、読む所 7 か所を「movs r3,#0」にして空ける（free_trainer_slide_table）
import os, re, sys, struct, zlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from asm import assemble
from charmap import enc, dec
from textwriter import TextWriter
from romscan import CODE_END as PROG_END     # プログラムと C の定数の終わり（v1.0.4: 0x2DD508。v1.0.1 は 0x340000）

ROOT = os.path.join(HERE, '..')
SRC = os.path.join(ROOT, 'roms', 'journey_v104.gba')
SRC_CRC = 0x10DC853A
OUT = os.environ.get('JP_OUT') or os.path.join(ROOT, 'work', 'journey_jp.gba')   # JP_OUT で出す先を変えられる（同時に何本も作るとき）

CODE_BASE = 0x1FF0400
CODE_END = 0x2000000
DATA_BASE = 0x11E47A8
DATA_END = 0x1235FB8
KEEP_OUT = (0x1FF03BC, 0x1FF03DC)     # v1.0.4 が使っている所（さわらない）
# トレーナーのスライドの表（DATA_BASE〜DATA_END）を読む命令（ldr r3,[rX,rY]）。表が全部 0 なので movs r3,#0 と同じ
SLIDE_TABLE_LOADS = {0x286EC8: b'\x83\x58', 0x286EF2: b'\x83\x58', 0x286EFC: b'\x8b\x58', 0x286FFA: b'\x1b\x58',
                     0x28712A: b'\x1b\x58', 0x2873EA: b'\x0b\x58', 0x28742A: b'\x0b\x58'}
SLIDE_TABLE_LITS = (0x286F0C, 0x2872B0)   # 表の先頭（0x091E47A8）を持つ定数
JP_SKIP = set(x.strip() for x in os.environ.get('JP_SKIP', '').split(',') if x.strip())
_STEPS = []


def step(name):
    """main() の 1 つの部分を動かすか。JP_SKIP にあれば とばす"""
    _STEPS.append(name)
    if name in JP_SKIP:
        print('【JP_SKIP】%s を とばした（v1.0.4 への移しかえが まだ）' % name)
        return False
    if os.environ.get('JP_TRACE'):
        print('[step] %s' % name, flush=True)
    return True


def free_trainer_slide_table(r):
    """データのあき領域（DATA_BASE〜DATA_END）を空ける。表が全部 0 で、読む所が 7 か所だけなのを確かめる"""
    assert r.src[DATA_BASE:DATA_END].count(0) == DATA_END - DATA_BASE, 'トレーナーのスライドの表が 0 でない'
    for lit in SLIDE_TABLE_LITS:
        assert struct.unpack_from('<I', r.src, lit)[0] == 0x08000000 + DATA_BASE, hex(lit)
    for a, ins in SLIDE_TABLE_LOADS.items():
        r.put(a, b'\x00\x23', ins)
    # 後ろのあき（プログラムを置く所）が FF なのも確かめる
    assert set(r.src[CODE_BASE:CODE_END]) == {0xFF}, 'プログラムのあき領域が空いていない'


class Rom:
    def __init__(self, data):
        self.d = bytearray(data)
        self.src = bytes(data)
        self.code = CODE_BASE
        self.free = None          # 使わなくなった所（textwriter.FreeList。main() が tw.free を入れる）
        self.spill = None         # プログラムの領域が足りないときに使う ほかの領域（main() が入れる）

    def put(self, off, b, expect=None):
        if expect is not None and bytes(self.d[off:off + len(expect)]) != expect:
            raise SystemExit('ちがう中身 %07X: %s（予定 %s）' % (off, self.d[off:off + len(expect)].hex(), expect.hex()))
        if off < KEEP_OUT[1] and off + len(b) > KEEP_OUT[0]:
            raise SystemExit('v1.0.4 が使っている所（%X〜%X）に書こうとした: %07X' % (KEEP_OUT + (off,)))
        if off + len(b) > len(self.d):
            raise SystemExit('ROM の外に書こうとした: %07X' % off)
        self.d[off:off + len(b)] = b

    def add_code(self, src, near=None, reach=0x3FF000):
        """プログラムを置いて、その ROM オフセット（4 の倍数）を返す。
        置く所：あき（使わなくなった英語の文の所。reclaim のあと）→ プログラムの領域 → データの領域。
        プログラムの中から ほかのプログラムへは、いままでどおり ldr/bx で飛ぶ（どこに置かれても届く）。
        near を わたすと、near から reach（bl の届く ±4MB より少し小さく）の中だけに置く（bl で呼ばれる所）"""
        size = len(assemble(src, CODE_BASE))          # 大きさは 4 の倍数の場所ならどこでも同じ
        ok = lambda o: near is None or (abs(o - near) <= reach and abs(o + size - near) <= reach)
        off = None
        if self.free is not None and self.free.iv:
            off = self.free.take(size, 4, near=near, reach=reach)
        if off is None and self.code + size <= CODE_END and ok(self.code):
            off = self.code
            self.code = (off + size + 3) & ~3
        if off is None and self.spill is not None and near is None:
            off = self.spill(size, 4)
        if off is None:
            raise SystemExit('プログラムのあき領域が足りない（%X + %X > %X%s）' % (
                self.code, size, CODE_END, '' if near is None else '、%X の近く' % near))
        b = assemble(src, off)
        assert len(b) == size, (hex(off), len(b), size)
        self.put(off, b)
        return off

    def long_bl(self, at, target, expect=None):
        """at（Thumb の bl の 4 バイト）を target（Thumb の関数の ROM オフセット）を呼ぶ形にする。
        bl の届かない所（±4MB の外）なら、at の近くのあきに中つぎ（r12 だけを使う。AAPCS で関数の呼び出しの
        間はこわしてよいレジスタ）を置いて、そこへの bl にする。中つぎの ROM オフセット（直接なら target）を返す"""
        def bl(a, t):
            o = t - (a + 4)
            if not -0x400000 <= o < 0x400000:
                return None
            o = (o >> 1) & 0x3FFFFF
            return struct.pack('<HH', 0xF000 | (o >> 11), 0xF800 | (o & 0x7FF))
        b = bl(at, target)
        via = target
        if b is None:
            # bx pc ; nop ; (ARM) ldr r12,[pc,#0] ; bx r12 ; .word target|1
            ven = struct.pack('<HHIII', 0x4778, 0x46C0, 0xE59FC000, 0xE12FFF1C, 0x08000001 + target)
            via = None
            if self.free is not None and self.free.iv:
                via = self.free.take(len(ven), 4, near=at)
            if via is None and abs(self.code - at) < 0x3FF000 and self.code + len(ven) <= CODE_END:
                via = self.code
                self.code += len(ven)
            if via is None:
                raise SystemExit('%X から届く所に中つぎを置けない（あきがない）' % at)
            self.put(via, ven)
            b = bl(at, via)
        self.put(at, b, expect)
        return via

    def hook(self, off, expect, stub_src):
        """off の命令（expect）を、あき領域のプログラムへ飛ぶ形にする。
        off は 4 の倍数で、expect は 8 バイト（ldr r3,[pc,#0]; bx r3; .word 先）。
        stub_src の中の RET は戻り先（off+8、Thumb）になる。"""
        assert off % 4 == 0 and len(expect) == 8
        stub = self.add_code(stub_src.replace('RET', '0x%X' % (0x08000000 + off + 8 + 1)))
        self.put(off, assemble('ldr r3, [pc, #0]\nbx r3\n.word 0x%X' % (0x08000000 + stub + 1), off), expect)


DEBUG_TP = """
        ldrb r1, [r0, #4]
        cmp r1, #DEBUG_TYPE
        bne 9f
        ldr r3, =0x0203F000
        ldr r1, [r3]
        adds r1, #64
        lsls r1, #21
        lsrs r1, #21
        str r1, [r3]
        adds r3, r3, r1
        adds r3, #64
        mov r12, r0
        movs r1, #0
8:
        ldr r2, [r0, r1]
        str r2, [r3, r1]
        adds r1, #4
        cmp r1, #0x30
        bne 8b
        ldr r0, [r0]
        subs r0, #8
8:
        ldrb r2, [r0]
        strb r2, [r3, r1]
        adds r0, #1
        adds r1, #1
        cmp r1, #0x40
        bne 8b
        mov r0, r12
9:
"""


def patch_japanese_font(r):
    """文字を全部日本語フォントで表示する（HeartSoul-JP の text.c の変更と同じ）"""
    # RenderText（v1.0.4 は 0x27448C）の入口で TextPrinter の japanese（0x23 バイト目の bit5）を立てる。
    # 入口の 8 バイト（push {r4-r7,lr}; mov lr,r11; mov r7,r10; mov r6,r9）をあき領域で行ってから もどる（0x274494 の mov r5,r8 へ）
    r.hook(0x27448C, bytes.fromhex('f0b5 de46 5746 4e46'.replace(' ', '')), '''
        push {r4, r5, r6, r7, lr}
        mov lr, r11
        mov r7, r10
        mov r6, r9
        movs r2, #0x23
        ldrb r1, [r0, r2]
        movs r2, #0x20
        orrs r1, r2
        ldr r3, [r0]
        ldrb r3, [r3]
        cmp r3, #0xF0
        beq 1f
        cmp r3, #0xAD
        bne 3f
        @ 「.」（日本語では「。」）は、すぐ後が数字のときだけ英語の字（0.7 m など）
        ldr r3, [r0]
        ldrb r3, [r3, #1]
        cmp r3, #0xA1
        blo 2f
        cmp r3, #0xAA
        bls 1f
        b 2f
3:
        cmp r3, #0xA1
        blo 2f
        cmp r3, #0xAA
        bls 1f
        cmp r3, #0xBA
        blo 2f
        cmp r3, #0xEE
        bhi 2f
1:
        bics r1, r2
2:
        movs r2, #0x23
        strb r1, [r0, r2]
''' + (DEBUG_TP.replace('DEBUG_TYPE', os.environ.get('DEBUG_TP', '1')) if os.environ.get('DEBUG_TP') else '') + '''
        ldr r3, =RET
        bx r3
        .ltorg
    ''')
    # 文字の幅の関数（GetGlyphWidth_Small など）が isJapanese に関係なく日本語の幅を返すように
    # （cmp r1,#1 ; beq → b）。自動の折り返し（BreakStringAutomatic）が英語の幅で計っていたため
    # → 数字・英字・「/」「:」（0xA1-0xAA・0xBA-0xEE・0xF0）だけは英語の字（幅がせまい）で描き、幅も英語で計る。
    #   Journey の画面は英語の字の幅で作られているので、数字（HP・PP・時計・ずかん番号）が日本語の幅 8 だと入りきらない。
    #   RenderText の入口で、次の字によって japanese の bit を立てる・下ろす（上のフック）。
    #   文字の幅の表（v1.0.4 は 0xFB5034、字体の番号と関数）の関数を、同じ決まりで isJapanese を決める関数に置きかえる
    def width_wrapper(f):
        return r.add_code('''
            cmp r0, #0xF0
            beq 1f
            cmp r0, #0xA1
            blo 2f
            cmp r0, #0xAA
            bls 1f
            cmp r0, #0xBA
            blo 2f
            cmp r0, #0xEE
            bhi 2f
        1:
            movs r1, #0
            b 3f
        2:
            movs r1, #1
        3:
            ldr r2, =0x%X
            bx r2
            .ltorg
        ''' % (0x08000001 + f))
    WIDTH_TABLE = 0xFB5034          # gGlyphWidthFuncs（v1.0.1 は 0xF81C2C）。字体の番号と幅の関数 × 16
    table = {}
    for i in range(16):
        fid, fn = struct.unpack_from('<II', r.src, WIDTH_TABLE + 8 * i)
        table[fid] = fn - 0x08000001
    assert sorted(table) == [0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 16], sorted(table)
    wrap = {}
    for i in range(16):
        fid, fn = struct.unpack_from('<II', r.src, WIDTH_TABLE + 8 * i)
        # 14・15・16 は描くときに FONT_SMALL・FONT_NORMAL にするので、幅もそれに合わせる
        f = table[{14: 0, 15: 0, 16: 1}.get(fid, fid)]
        if not (0x272A40 <= f < 0x272B90):      # GetGlyphWidth_* の並び（v1.0.4: 0x272A5C〜0x272B70。v1.0.1 は 0x2B0D00〜）
            continue
        if f not in wrap:
            wrap[f] = width_wrapper(f)
        r.put(WIDTH_TABLE + 8 * i + 4, struct.pack('<I', 0x08000001 + wrap[f]), struct.pack('<I', fn))
    # 字と字の間（letterSpacing）：英語の字（isJapanese 0）は描くときも計るときも 間を足さない。
    # 日本語の字は RenderText の後の 進める関数（0x274084）で「幅＋letterSpacing」進んでいたが、
    # Journey の窓の大きさ・右寄せ・まん中寄せは 英語の字のつもりで GetStringWidth(…, 0) などで計るので
    # リストの メニュー（letterSpacing 1）では 日本語 1 字ごとに 1 ドット はみ出していた
    # （ゲームの せつめいの一覧の「ピンボール: ニャース」など。「:」の幅（3）は描いた幅と同じ）。
    # 日本語の字も 英語の字と同じく 幅だけ進める（0x2740E8 の bpl → b）。
    # GetStringWidth（0x275224）の isJapanese は 0 のまま（幅は上の width_wrapper が字で決める。
    # 1 にすると 字ごとに letterSpacing を足して、描いた幅より広く計る）
    r.put(0x2740E8, b'\x0c\xe0', b'\x0c\xd5')
    # 字の絵が 幅の表より右へ はみ出していて、右が切れて描かれる英語の字（描くのは 幅のぶんだけ）：
    #   FONT_SMALL_NARROW（8）の「:」（幅 3。絵は FONT_SMALL と同じで 2〜4 ドット目）→ 2 ドット 左へ
    #   FONT_SMALL_NARROWER（11）の「1」（幅 4。かげが 4 ドット目）→ 1 ドット 左へ
    #   （幅は変えないので 窓や そろえの計算は そのまま。日本語の字は ぜんぶ 幅の中に おさまっている）
    def shift_glyph_left(glyphs, ch, n):
        for t in (0x00, 0x20):                 # 左上・左下のタイル（幅 8 以下の字は この 2 つだけ描く）
            a = glyphs + (ch << 6) + t
            old = bytes(r.src[a:a + 16])
            new = bytearray()
            for y in range(8):
                lo, hi = old[2 * y], old[2 * y + 1]
                px = [(hi >> (6 - 2 * k)) & 3 for k in range(4)] + [(lo >> (6 - 2 * k)) & 3 for k in range(4)]
                assert all(p in (0, 3) for p in px[:n]), (hex(a), px)     # 左に 字が ない
                px = px[n:] + [3] * n                  # 3 は 字の 下地
                hi = sum(p << (6 - 2 * k) for k, p in enumerate(px[:4]))
                lo = sum(p << (6 - 2 * k) for k, p in enumerate(px[4:]))
                new += bytes([lo, hi])
            r.put(a, bytes(new), old)
    assert r.src[0x79263C + 0xF0] == 3 and r.src[0x761A3C + 0xA2] == 4
    shift_glyph_left(0x79263C + 0x200, 0xF0, 2)
    shift_glyph_left(0x761A3C + 0x200, 0xA2, 1)
    # expansion の「幅 0 の空白」CHAR_ZWS（0x3A）は日本語では「げ」。RenderText で読みとばしていたので
    # （do { … } while (currChar == CHAR_ZWS)）、その beq を消す。自動の折り返し（BreakStringAutomatic 0x19D3C8）の区切りにもしない
    # （v1.0.4 の BreakStringAutomatic は cmp #0x3a が 2 か所。v1.0.1 の 3 か所目（幅の計算）は 文字ごとの幅の関数の呼び出しになった）
    r.put(0x27451A, b'\xc0\x46', b'\xf8\xd0')
    for a in (0x19D422, 0x19D478):
        r.put(a, b'\x00', b'\x3a')
    # GetGlyphWidth（0x2751DC）も isJapanese が 0 のとき CHAR_ZWS（＝げ）の幅を 0 にしていた（bne → b）。
    # 自動の折り返し（道具を拾ったときの説明・戦闘の文など）が「げ」を 0 ドットと計り、窓の右で切れていた
    r.put(0x2751EE, b'\x02\xe0', b'\x02\xd1')
    # StripLineBreaks（v1.0.4 は 0x19D0D0 の関数。v1.0.1 は 道具を拾ったときの窓の中に入っていた）：
    # 「ー」のあとの改行を CHAR_ZWS（＝げ）にするので、空白にする（movs r5,#0x3a → movs r5,#0）
    r.put(0x19D0DE, b'\x00\x25', b'\x3a\x25')
    # ずかんの まだ つかまえていない ポケモンの たかさ・おもさ（「??’??”」「????.? Lbs.」→「??? m」「???? kg」）
    # 「.」は あとが「?」だと「。」になるので点なし
    r.put(0x9BC870, bytes.fromhex('fc130cacacac00e1ff'), bytes.fromhex('fc130cacacb4acacb2ff'[:18]))
    r.put(0x9BC884, bytes.fromhex('acacacac00dfdbffffffff'), bytes.fromhex('acacacacadac00c6d6e7ad'))
    # 数字の 3 けたごとの「,」（お金など。0x272168 の関数）。日本語版のように付けない（bne → b）
    r.put(0x2721E2, b'\xee\xe7', b'\xee\xd1')
    # 戦闘の文の {名前} などを入れるとき（BattleStringExpand の写す所 0x94FF2）、空白を NBSP（0x39）にする。
    # 日本語の 0x39 は字なので空白のままにする（負けたときのせりふ・「しゅるい なまえ」の区切りなど）
    r.put(0x94FFA, b'\x00\x33', b'\x39\x33')
    # Journey が足した大きい英語フォント 14・15（体力ゲージの名前など）は日本語の字がないので、
    # 描くときは FONT_SMALL（0）の日本語の字で描く（FontFunc 0x274F04・0x274EE0 の「movs r2,#14/15」→「movs r2,#0」）
    r.put(0x274F10, b'\x00\x22', b'\x0e\x22')
    r.put(0x274EEC, b'\x00\x22', b'\x0f\x22')
    # 16x16 の英語フォント 16（戦闘のコマンドなど。FontFunc 0x274EBC）は FONT_NORMAL（1）の日本語の字で描く
    r.put(0x274EC8, b'\x01\x22', b'\x10\x22')
    # 右寄せの空白 CHAR_SPACER（0x77）は日本語の字では「ラ」になるので 0x00（空白）にする
    # （HeartSoul-JP の characters.h と同じ。数字の右寄せ・お金・StringFill などで文字として書くところだけ）
    # 手持ちの画面の「Lv5」：0x34（日本語では「ゃ」）を書いている所を F9 05（日本語フォントの Lv）にする
    # v1.0.4：0x6D762 movs r3,#0x34 ; 0x6D764 strb r3,[r7] ; mov r3,r9 ; movs r2,#0 ; ldrh r1,[r3,#0xa] ;
    # 0x6D76C adds r0,r7,#1 ; 0x6D76E movs r3,#3 ; bl ConvertIntToDecimalStringN。4 の倍数の 0x6D764 から 8 バイトをフックし、
    # 0x6D76E（movs r3,#3）へもどる（r0 = r7+2）
    r.hook(0x6D764, bytes.fromhex('3b704b4600225989'), '''
        movs r3, #0xF9
        strb r3, [r7]
        movs r3, #5
        strb r3, [r7, #1]
        mov r3, r9
        movs r2, #0
        ldrh r1, [r3, #0xa]
        adds r0, r7, #2
        ldr r3, =0x0806D76F
        bx r3
        .ltorg
    ''')
    assert r.src[0x6D762:0x6D764] == b'\x34\x23' and r.src[0x6D76C:0x6D770] == b'\x78\x1c\x03\x23'
    # ほかの「{LV}」（v1.0.1 は strh 0xFF34 で書いていた所 4 か所）は、v1.0.4 では「{LV}」だけの文（34 FF）を
    # StringCopy している。main() の patch_lv_literals で その定数を F9 05 FF の文へ付けかえる
    # CHAR_SPACER（0x77）を書く所（movs rX,#0x77）。v1.0.1 の 10 か所に当たる所：
    #   0x23FB62・0x23FCDE ConvertIntToDecimalStringN の右寄せ（2 つ）、0x1D88A0 ずかんの番号、0x1D9F06・0x1D9F14 ずかんの重さ、
    #   0x200540（{FC ..} の前の空白）、0xB2EFE（StringFill）、0x1A5B1C（gStringVar の初め）、0x1B8112・0x1B8142 PrintMoneyAmount
    for a in (0x23FB62, 0x23FCDE, 0x1D88A0, 0x1A5B1C, 0x1D9F06, 0x1D9F14, 0x200540, 0xB2EFE, 0x1B8112, 0x1B8142):
        r.put(a, b'\x00', b'\x77')


def nk(s):
    """英語の比べ方：Journey は名前を「Speed boost」のように小文字にしているので、大文字小文字と引用符を無視する"""
    return s.lower().replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')


def load_names():
    """{種類: {英語（nk）: 日本語}} と、全部をまとめたもの（種類で訳がちがうものはまとめから外す）"""
    import json
    D = json.load(open(os.path.join(ROOT, 'work', 'names_dict.json')))
    X = json.load(open(os.path.join(ROOT, 'tr', 'names_extra.json')))
    kinds, merged, bad = {}, {}, set()
    for k in D:
        # 「?????」のような字のない英語は、ほかの文（きのみの表の頭など）を指すポインタまで付けかえてしまうので外す
        kinds[k] = {nk(e): j for e, j in D[k].items() if any(c.isalpha() for c in e)}
    for k in X:
        kinds[k].update({nk(e): j for e, j in X[k].items()})
    for k in kinds:
        for key, j in kinds[k].items():
            if key in merged and merged[key] != j:
                bad.add(key)
            merged.setdefault(key, j)
    for key in bad:
        del merged[key]     # 種類によって訳がちがうもの（タイプ名と技名など）は、文章ごとに手で決める
    return kinds, merged


SPECIES_0 = 0x9C53AC - 0x2C - 0x108   # 種族の表 gSpeciesInfo（0x108 バイトおき。v1.0.1 は 0xABA760 - 0x2C - 0x108）
NUM_SPECIES = 1573                     # 1572（Glimmora）まで。1573・1574 は名前のない所（v1.0.4 では表の外のデータ）
ABILITY_0 = 0xF70EC8 - 0x1C            # 特性の表（0x1C バイトおき、名前 17 バイト。v1.0.1 は 0xB39320 - 0x1C）
NUM_ABILITIES = 320
STARTERS = 0x982C20                     # スターター選びの名前の表（v1.0.1 は 0xF67E88）
NUM_STARTERS = 29                       # 0〜28（Partner Eevee まで）。v1.0.1 では 34 件として後ろの別の表まで書いていた


def put_inline(r, off, size, jp, missing, en):
    b = enc(jp)
    if len(b) + 1 > size:
        missing.append(('長すぎ', '%07X' % off, en, jp))
        return
    r.put(off, b + b'\xff' * (size - len(b)))


def patch_names(r, tw, kinds, names, missing):
    """ポケモン・技・道具・特性の名前と説明（HeartSoul-JP の日本語）"""
    for i in range(1, NUM_SPECIES):
        o = SPECIES_0 + 0x108 * i
        for off, size in ((0x2C, 13), (0x1F, 13)):
            en = dec(r.d[o + off:o + off + size])
            if not en.strip('? ') or en.startswith('{'):
                continue
            if nk(en) in kinds['species']:
                put_inline(r, o + off, size, kinds['species'][nk(en)], missing, en)
            else:
                missing.append(('種族', '%07X' % (o + off), en))
    for i in range(1, NUM_ABILITIES):
        o = ABILITY_0 + 0x1C * i
        en = dec(r.d[o:o + 17])
        if nk(en) in kinds['abilities']:
            put_inline(r, o, 17, kinds['abilities'][nk(en)], missing, en)
        elif not en.startswith('-'):
            missing.append(('特性', '%07X' % o, en))
    # スターター選びの表（種族 2 バイト＋名前 16 バイト＋2 バイト、0x14 おき、29 件）
    assert dec(r.src[SPECIES_0 + 0x108 + 0x2C:SPECIES_0 + 0x108 + 0x2C + 9]) == 'Bulbasaur'
    assert dec(r.src[ABILITY_0 + 0x1C:ABILITY_0 + 0x1C + 6]) == 'Stench'
    for i in range(NUM_STARTERS):
        o = STARTERS + 0x14 * i
        sp = struct.unpack_from('<H', r.src, o)[0]
        assert 0 < sp < NUM_SPECIES and r.src.find(b'\xff', o + 2, o + 18) > o + 2, (i, sp)
        jp = r.d[SPECIES_0 + 0x108 * sp + 0x2C:SPECIES_0 + 0x108 * sp + 0x2C + 13]
        jp = jp[:jp.index(0xFF)]
        r.put(o + 2, jp + b'\xff' * (16 - len(jp)))
    n = 0
    for t, en in list(tw.strings(3)):
        j = names.get(nk(en))
        if j:
            tw.replace(t, enc(j))
            n += 1
    return n


def load_tr():
    """tr/src と tr/ja から {英語: 日本語}"""
    import glob
    from check_tr import read_tr
    out = {}
    for p in sorted(glob.glob(os.path.join(ROOT, 'tr', 'ja', '*.txt'))):
        src = read_tr(os.path.join(ROOT, 'tr', 'src', os.path.basename(p)))
        for k, j in read_tr(p).items():
            if k in src and j.strip() != '-':
                # 話し手つきの文は日本版ファイアレッドと同じく最後の 』 をつけない
                if re.match(r'^[^『』{]{1,10}『', j) and j.endswith('』') and j.count('『') == 1:
                    j = j[:-1]
                out[src[k]] = j
    # 短くて取り出しから外れる文（tr/manual.txt）
    lines = []
    for mf in sorted(glob.glob(os.path.join(ROOT, 'tr', 'manual*.txt'))):
        lines += [l for l in open(mf, encoding='utf-8').read().split('\n') if not l.startswith('#')]
    for i, l in enumerate(lines):
        if l.startswith('@@ ') and lines[i + 1] != '-':      # 「-」は英語のまま
            out.setdefault(l[3:], lines[i + 1])
    # 数の 3 けたごとの「,」は 日本語の字では「・」「.」に見える（日本版ファイアレッドは「1000円」のように 区切らない）
    for k in out:
        out[k] = re.sub(r'(?<=[0-9０-９]),(?=[0-9０-９]{3})', '', out[k])
    return out


def strip_speaker(tr):
    """Journey は話し手の名前を名前の窓（0x6FA3B8 からの表：番号・文・名前、1485 件。v1.0.1 は 0xEEB4B0）に出し、
    文の頭の「Name: 」を消して表示する。日本語では「ママ『」の形なので、表にある文は頭の名前を外す"""
    import struct
    d = open(SRC, 'rb').read()
    out = dict(tr)
    n = 0
    assert struct.unpack_from('<III', d, 0x6FA3B8)[0] == 165 and struct.unpack_from('<I', d, 0x6FE954 - 8)[0] >> 24 == 8
    for o in range(0x6FA3B8, 0x6FE954, 12):
        _, t, nm = struct.unpack_from('<III', d, o)
        if not nm:
            continue
        t -= 0x08000000
        en = dec(d[t:d.find(b'\xff', t)])
        j = out.get(en)
        pre = r'^([^『』{\\]{1,10}|\{FD 0[0-9]\})『'
        if j and re.match(pre, j) and re.match(r'^([^:{]{1,12}|\{FD 0[0-9]\}): ', en):
            out[en] = re.sub(pre, '', j)
            n += 1
    print('名前の窓の文から話し手を外した', n, '件')
    return out


def patch_text(tw, tr):
    n = 0
    for t, en in list(tw.strings(2)):
        j = tr.get(en)
        if j is not None:
            tw.replace(t, enc(j))
            n += 1
    return n


def patch_inline_strcat_adds(r):
    """movs rA,#0 ; ldr rB,=文 ; strb rA,[x] ; … ; adds rA,#c ; strb rA,[x] ; ldrb rA,[rB,#1]
    （空白を書いてから文をつなげる。分類＋「ポケモン」など）。adds を ldrb rA,[rB] にする"""
    d0 = open(SRC, 'rb').read()
    d = r.d
    n = 0
    for j in range(8, PROG_END - 8, 2):
        if d0[j + 1] & 0xF8 != 0x30:
            continue
        ra, c = d0[j + 1] & 7, d0[j]
        if bytes(d[j:j + 2]) != bytes(d0[j:j + 2]):
            continue
        h1, l1 = d0[j + 3], d0[j + 2]
        if not (h1 == 0x70 and l1 & 7 == ra and l1 & 0xC0 == 0):
            continue
        h2, l2 = d0[j + 5], d0[j + 4]
        if not (h2 == 0x78 and l2 & 0xC7 == 0x40 | ra):
            continue
        rb = (l2 >> 3) & 7
        # 前の 6 命令に movs rA,#0 と ldr rB,=文
        okz = any(d0[j - 2 * k] == 0 and d0[j - 2 * k + 1] == 0x20 | ra for k in range(1, 7))
        lit = None
        for k in range(1, 7):
            q = j - 2 * k
            if d0[q + 1] == 0x48 | rb:
                lit = ((q + 4) & ~3) + d0[q] * 4
                break
        if not okz or lit is None:
            continue
        p0 = struct.unpack_from('<I', d0, lit)[0] - 0x08000000
        p1 = struct.unpack_from('<I', d, lit)[0] - 0x08000000
        if not (PROG_END <= p0 < len(d0)) or d0[p0] != c or not (0 <= p1 < len(d)) or d[p1] == c:
            continue
        r.put(j, bytes([(rb << 3) | ra, 0x78]))
        n += 1
    return n


def patch_inline_strcat(r):
    """文のコピーを展開した所で、1文字目だけを movs rA,#c で作り、2文字目からを文から読んでいる形
    （「The wild 」などを文の後ろにつなげる）。近く（前後 3 命令）に文を指す ldr があり、
    すぐ後に strb rA がある movs だけを、新しい文の1文字目にする"""
    d0 = open(SRC, 'rb').read()
    d = r.d
    n = 0
    for j in range(0, PROG_END - 16, 2):
        if d0[j + 1] & 0xF8 != 0x20:
            continue
        ra, c = d0[j + 1] & 7, d0[j]
        if d[j] != c:
            continue
        # すぐ後（4 命令以内）に strb rA
        ok = False
        for k in range(1, 5):
            h, l = d0[j + 2 * k + 1], d0[j + 2 * k]
            if (h & 0xF8 == 0x70 and l & 7 == ra) or (h & 0xFE == 0x54 and l & 7 == ra):
                ok = True
                break
        if not ok:
            continue
        for k in (-3, -2, -1, 1, 2, 3):
            q = j + 2 * k
            if d0[q + 1] & 0xF8 != 0x48:
                continue
            lit = ((q + 4) & ~3) + d0[q] * 4
            if lit + 4 > len(d0):
                continue
            p0 = struct.unpack_from('<I', d0, lit)[0] - 0x08000000
            p1 = struct.unpack_from('<I', d, lit)[0] - 0x08000000
            if not (PROG_END <= p0 < len(d0)) or not (0 <= p1 < len(d)) or d0[p0] != c:
                continue
            if d[p1] != c and d0[p0 + 1] != 0xFF:
                rb = d0[q + 1] & 7
                if k == -1 and rb != ra:
                    # すぐ前の ldr rB,=文 → 1文字目も文から読む（ldrb rA,[rB]）。ほかの所から
                    # rB に別の文を入れてここへ飛んでくる（「The wild」と「The opposing」で共有）こともあるため
                    r.put(j, bytes([(rb << 3) | ra, 0x78]), bytes([c, 0x20 | ra]))
                else:
                    r.put(j, bytes([d[p1]]), bytes([c]))
                n += 1
                break
    return n


def patch_inline_first_char(r, tw):
    """コンパイラが文のコピーを展開して、最初の1文字を命令（movs rX,#文字）に書きこんでいる所を直す。
    形：ldr r1,=文 ; adds r1,#1 で2文字目からコピーし、1文字目は movs か subs（0xFF から引く）で作る"""
    d = r.d
    fixed, left = 0, []
    ok_t = set()
    for t, (eb, jb) in tw.first.items():
        for p in tw.refs[t]:
            if p % 4 or p >= PROG_END:      # プログラムの定数だけ（v1.0.1 では 0x1000000 で切っていた）
                continue
            for a in range(max(0, p - 1020) & ~1, p, 2):
                h = d[a] | d[a + 1] << 8
                if h & 0xF800 != 0x4800 or ((a + 4) & ~3) + (h & 0xFF) * 4 != p:
                    continue
                rd = (h >> 8) & 7
                if not any((d[a + 2 * k] | d[a + 2 * k + 1] << 8) == 0x3000 | rd << 8 | 1 for k in range(1, 4)):
                    continue
                done = False
                for k in range(-8, 9):
                    b = a + 2 * k
                    x = d[b] | d[b + 1] << 8
                    if x & 0xF800 == 0x2000 and x & 0xFF == eb:          # movs rX,#英語の1文字目
                        d[b] = jb
                        done = True
                        break
                    if x & 0xF800 == 0x3800 and x & 0xFF == 0xFF - eb:   # subs rX,#(FF-1文字目)
                        d[b] = 0xFF - jb
                        done = True
                        break
                if not done:
                    # movs rX,#k … adds rX,#n（k+n が1文字目）の形
                    for k in range(-8, 9):
                        b = a + 2 * k
                        x = d[b] | d[b + 1] << 8
                        if x & 0xF800 != 0x3000:
                            continue
                        rx, n = (x >> 8) & 7, x & 0xFF
                        for m in range(1, 18):
                            c = b - 2 * m
                            y = d[c] | d[c + 1] << 8
                            if y & 0xFF00 == 0x2000 | rx << 8:
                                kk = y & 0xFF
                                if kk + n == eb and 0 <= jb - kk < 256:
                                    d[b] = jb - kk
                                    done = True
                                break
                        if done:
                            break
                if done:
                    fixed += 1
                    ok_t.add(t)
                else:
                    left.append('%07X' % t)
    return fixed, sorted(set(x for x in left if int(x, 16) not in ok_t))


# ポインタで直接指されていない文（メインメニューの項目など）。同じ場所に、英語より短い日本語を書く
INPLACE = [
    # パソコンのメニュー（v1.0.4 はプログラムの定数と 0x08F953xx の表から指されている）。後ろに FF を残すため room は英語＋1
    (0xFA5874, 'Log off', 'おわる', 8),
    (0xFA5894, 'Bill’s PC', 'マサキの パソコン', 10),
    (0xFA588C, '{FD 01}’s PC', '{FD 01}のパソコン', 8),
    (0x9BB390, 'Mailbox', 'メールボックス', 8),
    # スタッフロールの最初のページ（プログラムが 0x0857EC5C＋0x38 で指す。ポインタがないので tw.strings() に入らない）
    (0x57EC94, 'Pokémon firered version\\nstaff', 'ポケットモンスター ファイアレッド\\nスタッフ'),
    # タイプの名前（gTypesInfo の中にじかに入っている。ずかんのけんさくなど）
    (0x52F810, 'Normal', 'ノーマル', 9),
    (0x52F838, 'Fighting', 'かくとう', 9),
    (0x52F860, 'Flying', 'ひこう', 9),
    (0x52F888, 'Poison', 'どく', 9),
    (0x52F8B0, 'Ground', 'じめん', 9),
    (0x52F8D8, 'Rock', 'いわ', 9),
    (0x52F900, 'Bug', 'むし', 9),
    (0x52F928, 'Ghost', 'ゴースト', 9),
    (0x52F950, 'Steel', 'はがね', 9),
    (0x52F978, '???', '？？？', 9),
    (0x52F9A0, 'Fire', 'ほのお', 9),
    (0x52F9C8, 'Water', 'みず', 9),
    (0x52F9F0, 'Grass', 'くさ', 9),
    (0x52FA18, 'Electric', 'でんき', 9),
    (0x52FA40, 'Psychic', 'エスパー', 9),
    (0x52FA68, 'Ice', 'こおり', 9),
    (0x52FA90, 'Dragon', 'ドラゴン', 9),
    (0x52FAB8, 'Dark', 'あく', 9),
    (0x52FAE0, 'Fairy', 'フェアリー', 9),
    (0x52FB08, 'Stellar', 'ステラ', 9),
    # ポケトレ（DexNav）の画面
    (0x5B9F94, 'Loot', 'もちもの'),
    (0x5B9FD8, 'Find it ', 'みつけて', 8),          # 後ろの「to scan」（0x5B9FE0）は別に読まれていて、tr で「しらべる」
    (0x5B9FE8, 'its loot.', 'もちものを みよう'),
    (0x5B9FF4, 'It never drops', 'なにも もっていない'),
    (0x5BA004, 'items.', 'ようだ'),
    (0x5B9EBC, 'No signal here.', 'ここでは つかえない'),
    (0x5BA090, 'Chain {FD 02}', 'れんさ {FD 02}'),
    (0x5BA09C, '{F8 00}Find {F8 03}Mark {F8 01}Exit', '{F8 00}さがす {F8 03}しるし {F8 01}やめる'),
    (0x5BA118, 'Trees', 'き'),
    # トレーナーの しゅるい（gTrainerClasses の中、13 バイト）
    (0x52F0B8, 'Hiker', 'やまおとこ', 12),
    (0x52F0C8, 'Team Aqua', 'アクアだん', 12),
    (0x52F0E8, 'Cooltrainer', 'エリートトレーナー', 12),
    (0x52F0F8, 'Bird Keeper', 'とりつかい', 12),
    (0x52F108, 'Collector', 'コレクター', 12),
    (0x52F118, 'Swimmer♂', 'かいパンやろう', 12),
    (0x52F128, 'Team Magma', 'マグマだん', 12),
    (0x52F138, 'Expert', 'たつじん', 12),
    (0x52F148, 'Aqua Admin', 'アクアだんかんぶ', 12),
    (0x52F158, 'Black Belt', 'からておう', 12),
    (0x52F168, 'Aqua Leader', 'アクアだんリーダー', 12),
    (0x52F178, 'Hex Maniac', 'オカルトマニア', 12),
    (0x52F188, 'Aroma Lady', 'アロマなおねえさん', 12),
    (0x52F198, 'Ruin Maniac', 'いせきマニア', 12),
    (0x52F1A8, 'Interviewer', 'インタビュアー', 12),
    (0x52F1B8, 'Tuber', 'うきわガール', 12),
    (0x52F1C8, 'Tuber', 'うきわボーイ', 12),
    (0x52F1D8, 'Lady', 'おじょうさま', 12),
    (0x52F1E8, 'Beauty', 'おとなのおねえさん', 12),
    (0x52F1F8, 'Rich Boy', 'おぼっちゃま', 12),
    (0x52F208, 'Pokémaniac', 'マニア', 12),
    (0x52F218, 'Guitarist', 'ギタリスト', 12),
    (0x52F228, 'Kindler', 'ひのたまおやじ', 12),
    (0x52F238, 'Camper', 'キャンプボーイ', 12),
    (0x52F248, 'Picnicker', 'ピクニックガール', 12),
    (0x52F258, 'Bug Maniac', 'むしとりマニア', 12),
    (0x52F268, 'Psychic', 'サイキッカー', 12),
    (0x52F278, 'Gentleman', 'ジェントルマン', 12),
    (0x52F288, 'Elite Four', 'してんのう', 12),
    (0x52F298, 'Leader', 'ジムリーダー', 12),
    (0x52F2A8, 'School Kid', 'じゅくがえり', 12),
    (0x52F2B8, 'Sr. And Jr.', 'おやこ', 12),
    (0x52F2C8, 'Winstrate', 'ウィンストレイト', 12),
    (0x52F2D8, 'Pokéfan', 'だいすきクラブ', 12),
    (0x52F2E8, 'Youngster', 'たんぱんこぞう', 12),
    (0x52F2F8, 'Champion', 'チャンピオン', 12),
    (0x52F308, 'Fisherman', 'つりびと', 12),
    (0x52F318, 'Triathlete', 'トライアスリート', 12),
    (0x52F328, 'Dragon Tamer', 'ドラゴンつかい', 12),
    (0x52F338, 'Ninja Boy', 'にんじゃごっこ', 12),
    (0x52F348, 'Battle Girl', 'バトルガール', 12),
    (0x52F358, 'Parasol Lady', 'パラソルおねえさん', 12),
    (0x52F368, 'Swimmer♀', 'ビキニのおねえさん', 12),
    (0x52F378, 'Twins', 'ふたごちゃん', 12),
    (0x52F388, 'Sailor', 'ふなのり', 12),
    (0x52F398, 'Cooltrainer', 'エリートトレーナー', 12),
    (0x52F3A8, 'Magma Admin', 'マグマだんかんぶ', 12),
    (0x52F3C8, 'Bug Catcher', 'むしとりしょうねん', 12),
    (0x52F3E8, 'Magma Leader', 'マグマだんリーダー', 12),
    (0x52F3F8, 'Lass', 'ミニスカート', 12),
    (0x52F408, 'Young Couple', 'ラブラブカップル', 12),
    (0x52F418, 'Old Couple', 'ろうふうふ', 12),
    (0x52F428, 'Sis And Bro', 'きょうだい', 12),
    (0x52F438, 'Salon Maiden', 'サロンメイデン', 12),
    (0x52F448, 'Dome Ace', 'ドームエース', 12),
    (0x52F458, 'Palace Maven', 'パレスガーディアン', 12),
    (0x52F468, 'Arena Tycoon', 'アリーナキャプテン', 12),
    (0x52F478, 'Factory Head', 'ファクトリーヘッド', 12),
    (0x52F488, 'Pike Queen', 'チューブクイーン', 12),
    (0x52F498, 'Pyramid King', 'ピラミッドキング', 12),
    (0x52F4B8, 'Youngster', 'たんぱんこぞう', 12),
    (0x52F4C8, 'Bug Catcher', 'むしとりしょうねん', 12),
    (0x52F4D8, 'Lass', 'ミニスカート', 12),
    (0x52F4E8, 'Sailor', 'ふなのり', 12),
    (0x52F4F8, 'Camper', 'キャンプボーイ', 12),
    (0x52F508, 'Picnicker', 'ピクニックガール', 12),
    (0x52F518, 'Pokémaniac', 'マニア', 12),
    (0x52F528, 'Super Nerd', 'りかけいのおとこ', 12),
    (0x52F538, 'Hiker', 'やまおとこ', 12),
    (0x52F548, 'Biker', 'ぼうそうぞく', 12),
    (0x52F558, 'Burglar', 'どろぼう', 12),
    (0x52F568, 'Engineer', 'こうじいん', 12),
    (0x52F578, 'Fisherman', 'つりびと', 12),
    (0x52F588, 'Swimmer♂', 'かいパンやろう', 12),
    (0x52F598, 'Cue Ball', 'スキンヘッズ', 12),
    (0x52F5A8, 'Gamer', 'ギャンブラー', 12),
    (0x52F5B8, 'Beauty', 'おとなのおねえさん', 12),
    (0x52F5C8, 'Swimmer♀', 'ビキニのおねえさん', 12),
    (0x52F5D8, 'Psychic', 'サイキッカー', 12),
    (0x52F5E8, 'Rocker', 'ロッカー', 12),
    (0x52F5F8, 'Juggler', 'ジャグラー', 12),
    (0x52F608, 'Tamer', 'もうじゅうつかい', 12),
    (0x52F618, 'Bird Keeper', 'とりつかい', 12),
    (0x52F628, 'Black Belt', 'からておう', 12),
    (0x52F638, 'Rival', 'ライバル', 12),
    (0x52F648, 'Scientist', 'けんきゅういん', 12),
    (0x52F658, 'Boss', 'ボス', 12),
    (0x52F668, 'Leader', 'ジムリーダー', 12),
    (0x52F678, 'Team Rocket', 'ロケットだん', 12),
    (0x52F688, 'Cooltrainer', 'エリートトレーナー', 12),
    (0x52F698, 'Elite Four', 'してんのう', 12),
    (0x52F6A8, 'Gentleman', 'ジェントルマン', 12),
    (0x52F6B8, 'Rival', 'ライバル', 12),
    (0x52F6C8, 'Champion', 'チャンピオン', 12),
    (0x52F6D8, 'Channeler', 'きとうし', 12),
    (0x52F6E8, 'Twins', 'ふたごちゃん', 12),
    (0x52F6F8, 'Cool Couple', 'いきなカップル', 12),
    (0x52F708, 'Young Couple', 'ラブラブカップル', 12),
    (0x52F718, 'Crush Kin', 'からてきょうだい', 12),
    (0x52F728, 'Sis And Bro', 'きょうだい', 12),
    (0x52F758, 'Crush Girl', 'バトルガール', 12),
    (0x52F768, 'Tuber', 'うきわガール', 12),       # ナナシマの うきわ（Amira・Alexis）は 女の子だけ（絵 120、FR の日本語版も うきわガール）
    (0x52F798, 'Aroma Lady', 'アロマなおねえさん', 12),
    (0x52F7A8, 'Ruin Maniac', 'いせきマニア', 12),
    (0x52F7B8, 'Lady', 'おじょうさま', 12),
    (0x52F7C8, 'Painter', 'えかき', 12),
    # 「{PKMN}」で始まる トレーナーの種類（英語のまま残っていた）
    (0x52F0A8, '{PKMN} Trainer', 'ポケモントレーナー', 12),
    (0x52F0D8, '{PKMN} Breeder', 'ポケモンブリーダー', 12),
    (0x52F3B8, '{PKMN} Trainer', 'ポケモントレーナー', 12),
    (0x52F3D8, '{PKMN} Ranger', 'ポケモンレンジャー', 12),
    (0x52F4A8, '{PKMN} Trainer', 'ポケモントレーナー', 12),
    (0x52F738, '{PKMN} Prof.', 'ポケモンはかせ', 12),
    (0x52F748, '{PKMN} Trainer', 'ポケモントレーナー', 12),
    (0x52F778, '{PKMN} Breeder', 'ポケモンブリーダー', 12),
    (0x52F788, '{PKMN} Ranger', 'ポケモンレンジャー', 12),
    (0x52F7D8, '{PKMN} Master', 'ポケモンマスター', 12),     # サトシ（トレーナー 673、クラス 0x74）
    # ずかんの まだ つかまえていない ポケモンの たかさ・おもさ（ヤード・ポンドの「??’??”」「????.? Lbs.」）。
    # 「.」は あとが「?」だと「。」になるので点なしで
    # 本だなの文（スクリプトからそろっていないポインタで指されている）
    (0x41EFEA, 'It’s filled with all sorts of books.', 'いろいろな ほんが ぎっしり つまっている'),
    # クラフト（材料から道具を作る）。v1.0.4 ではプログラムの定数から指されている（v1.0.1 は +0x54 で読まれていてポインタがなかった）。
    # 「There is not enough room in the Bag.…」（0x577788）は tr/ja/jo_148.txt の訳が その場に入るので ここには 書かない
    (0x579C58, 'You crafted {FD 02} {FD 03}!\\nPut away in the {FD 04} pocket.', '{FD 03}を {FD 02}こ つくった！\\n{FD 04}ポケットに しまった！'),
    # トレーナーカード（.rodata の中。「Time」は v1.0.4 では 0xFA4A20 の文で、0x27FE34 の定数 1 つだけから指されている）
    (0x11CB108, 'TIME', 'じかん'),
    (0xFA4A20, 'Time', 'じかん'),
    (0x11CB118, 'TRAINER CARD', 'トレーナーカード'),
    (0x11CB360, 'RECORDS', 'きろく'),
    (0x11CB36B, 'Back', 'もどる'),
    # お金の表示（ショップ・バッグなど。v1.0.4 はプログラムの定数 10 か所から、すべて お金の表示）。日本語は数字のあとに 円
    (0xFA7100, '¥{FD 02}', '{FD 02}円'),
    (0xFA7790, 'Fly to where?', 'どこへ とぶ？'),   # そらをとぶ の地図（前のバイトが FF でなく、ポインタもない）
    (0xFA56D4, 'Now on:', 'いまは'),   # デパートの エレベーター（関数の中の文で、取り出しから外れていた）
    (0x6FF6E8, 'Now on:', 'いまは'),
    (0x531104, 'What will\\n{FD 23} do?', '{FD 23}は\\nどうする？'),   # サファリの たたかい
    (0x527B3C, 'What will the\\nold man do?', 'おじいさんは\\nどうする？'),
    (0xFA782C, 'League champion!\\nCongratulations!', 'リーグ チャンピオン！\\nおめでとう！'),   # でんどういり の画面
    (0x5847FC, '\\n\\n\\nAkira kinashi\\n\\n\\n', '\\n\\n\\nキナシ アキラ\\n\\n\\n'),   # スタッフロール
    (0x531003, 'Yes\\nNo', 'はい\\nいいえ'),   # しょうぶを やめるときの えらぶ所
    (0xFA0978, 'Ability', 'とくせい'),      # てもちの画面の見出し
    (0xFA0754, 'Ability', 'とくせい'),
    (0xFAFF70, 'Relearn', 'おぼえる'),      # 能力の画面の下の帯（5 字だと A ボタンの絵に重なる）（構造体の中にあり、ポインタで指されていない）
    (0xFAFF78, 'Info', 'せつめい'),
    # ずかん（HGSS ふう）のステータスの所。.rodata の中にあり、ポインタで指されていない
    (0x9C0910, 'Lvl', '{F9 05}'),
    (0x9C0918, 'Spe', 'すば'),
    (0x9C091C, 'Atk', 'こう'),
    (0x9C0920, 'Sp.a', 'とこ'),
    (0x9C0928, 'Def', 'ぼう'),
    (0x9C092C, 'Sp.d', 'とぼ'),
    (0x9C0950, 'Catch%: ', 'ほかく: '),
    (0x9C095C, 'Legendary', 'でんせつ'),
    (0x9C0968, 'Very hard', 'むずかしい'),
    (0x9C0974, 'Difficult', 'ややむずい'),
    (0x9C0980, 'Medium', 'ふつう'),
    (0x9C0990, 'Easy', 'かんたん'),
    (0x9C0998, 'Grow: ', 'そだち '),
    (0x9C09A0, 'Med. Fast', 'ややはやい'),
    (0x9C09AC, 'Erratic', 'ばらばら'),
    (0x9C09B4, 'Fluctuating', 'へんどう'),
    (0x9C09C0, 'Med. Slow', 'ややおそい'),
    (0x9C09CC, 'Fast', 'はやい'),
    (0x9C09D4, 'Slow', 'おそい'),
    (0x9C09DC, 'EXP yield: ', 'けいけんち: '),
    (0x9C09E8, 'Friendship:', 'なつきど:'),
    (0x9C0A04, 'Hatch steps:', 'ふか ほすう:'),
    (0x9C0A84, 'Water {F9 0B}', 'すいちゅう{F9 0B}'),
    (0x9C0B30, '{F8 00}Toggle   {F8 0A}Moves', '{F8 00}きりかえ   {F8 0A}わざ'),
    (0x9BE988, 'Area Unknown', 'ぶんぷ ふめい'),
    # 種族 0（と おかしな番号）の分類（GetSpeciesCategory 0x1E8D0C が gSpeciesInfo[0] の分類を返す。v1.0.1 は PTR_TEXT の 0x1ADDD0）
    (0x9C5297, 'Unknown', 'ふめい', 13),
    (0x9BC858, '----------', 'ーーーーーー'),          # ずかんの一覧のまだ見ていない所（0x9BC850 の構造体の +8）
    (0xFA7948, 'Cry of', 'なきごえ'),
    (0x9BE960, '{F8 0A} Day', '{F8 0A} ひる'),
    (0x946E84, 'Player', 'しゅじんこう'),
    (0x946E90, 'Pokédex', 'ずかん'),
    (0x946E98, 'Time', 'じかん'),
    (0x946EA0, 'Badges', 'バッジ'),
    (0x947104, 'New Game', 'さいしょから'),
    (0x947114, 'Options', 'せってい'),
    (0x947174, 'Continue', 'つづきから'),
    (0x94718C, 'Mystery Gift', 'ふしぎなおくりもの'),
    (0x94719C, 'Mystery Gift', 'ふしぎなおくりもの'),
    (0x9471AC, 'Mystery Events', 'ふしぎなできごと'),
    (0x981E2C, 'Rival’s name?', 'ライバルの なまえは？'),
    # バトルファクトリーの はい／いいえ（v1.0.4 では 0xFA2Fxx・0xFA30xx の文で、それぞれ定数 1 つだけから指されている。
    # 「No」のあとの 00 は 4 バイトそろえの すき間なので使える）
    (0xFA3038, 'Yes', 'はい'),
    (0xFA3034, 'No', 'いいえ', 3),
    (0xFA2FA8, 'Yes', 'はい'),
    (0xFA2FA4, 'No', 'いいえ', 3),
    (0xFA35A0, 'Yes\\nNo', 'はい\\nいいえ'),     # はい／いいえの窓（gText_YesNo）
    # 最初の町を選ぶ一覧（名前 16 バイト＋4 バイト）
    (0x982B44, 'Pallet Town', 'マサラタウン'),
    (0x982B58, 'Viridian City', 'トキワシティ'),
    (0x982B6C, 'Pewter City', 'ニビシティ'),
    (0x982B80, 'Cerulean City', 'ハナダシティ'),
    (0x982B94, 'Amber Town', 'アンバータウン'),
    (0x982BA8, 'Vermilion City', 'クチバシティ'),
    (0x982BBC, 'Lavender Town', 'シオンタウン'),
    (0x982BD0, 'Celadon City', 'タマムシシティ'),
    (0x982BE4, 'Fuchsia City', 'セキチクシティ'),
    (0x982BF8, 'Saffron City', 'ヤマブキシティ'),
    (0x982C0C, 'Cinnabar Island', 'グレンじま'),
]


def alloc_raw(tw, b):
    """FF をつけずにデータを置く（4 バイトそろえ）。あき（reclaim のあと）→ データの領域 → プログラムの領域"""
    return tw.place(bytes(b), 4)


def reclaim_space(r, tw):
    """使わなくなった英語の文の所を あきにする（reclaim.collect）。これより後の tw.alloc・alloc_raw・r.add_code が使う。
    この後の処理は、英語の文を r.d から読まないこと（r.src を読む）。tw.replace はあきの所を英語版で見る"""
    import reclaim
    avoid = [(0, PROG_END), (CODE_BASE, CODE_END), (DATA_BASE, DATA_END), KEEP_OUT]
    from textwriter import SCRIPT_LO, SCRIPT_HI
    # そろっていないポインタがありうる所：プログラムのあとの定数（たたかいのスクリプトなどがあるかもしれない）・
    # マップのスクリプト・日本語化で書いた所
    uranges = [(0x2A8B00, SCRIPT_HI), (DATA_BASE, tw.pos), (CODE_BASE, r.code)]
    iv, stat = reclaim.collect(r, tw, PROG_END, avoid, uranges)
    print('使わなくなった英語の文の所: %s' % ', '.join('%s %s' % kv for kv in stat.items()))
    for a, b in iv:
        tw.free.add(a, b)
    tw.freed = iv
    if os.environ.get('JP_FREE_OUT'):
        # あきの区間を書き出す（ハーネスで、ゲームがその所を読まないか確かめるのに使う）
        with open(os.environ['JP_FREE_OUT'], 'w') as f:
            for a, b in iv:
                f.write('%08X %08X\n' % (0x08000000 + a, 0x08000000 + b))
    return iv


ITEMS_0 = 0x8C8538      # gItemsInfo（0x30 バイトおき、名前 +0、複数形の名前 +4。v1.0.1 は 0xAAE980）


def patch_item_plural(r):
    """複数形の名前がない道具は英語の「s」を足す処理になるので、複数形の欄に名前を入れる"""
    n = 0
    for i in range(984):        # 道具は 0〜983（TM196）。その後ろは別のデータ
        o = ITEMS_0 + 0x30 * i
        name, plural = struct.unpack_from('<II', r.d, o)
        if plural == 0 and 0x08000000 <= name < 0x0A000000:
            t = name - 0x08000000
            e = r.d.find(b'\xff', t, t + 40)
            if 0 < e - t < 20:
                struct.pack_into('<I', r.d, o + 4, name)
                n += 1
    return n


# 表の中のポインタ（文の前が FF でないので取り出しから外れる）を、日本語の文へ付けかえる
PTR_TEXT = [
    (0x56E22C, 'Brendan', 'ユウキ'),   # しんじんトレーナーの えらぶ画面
    (0x5B161C, 'Brendan', 'ユウキ'),
    (0xF78C80, 'Brendan', 'ユウキ'),        # ポケナビの とうろくの表
    (0x56E25C, 'May', 'ハルカ'),
    (0x5B1628, 'May', 'ハルカ'),
    (0xF78D10, 'May', 'ハルカ'),
    (0x1FEDE0, 'Box', 'ボックス'),     # はじめの ボックスの名前（ボックス1 など）
    # わざの名前で英語のまま残っていたもの（ほかの文と同じ英語なので辞書の置きかえから外れていた）
    (0x9701C0, 'Bite', 'かみつく'),
    (0x970C00, 'Thunderbolt', '10まんボルト'),
    (0x970C80, 'Thunder', 'かみなり'),
    (0x970E80, 'Hypnosis', 'さいみんじゅつ'),
    (0x970EC0, 'Meditate', 'ヨガのポーズ'),
    (0x971080, 'Screech', 'いやなおと'),
    (0x971440, 'Metronome', 'ゆびをふる'),
    (0x9715C0, 'Sludge', 'ヘドロこうげき'),
    (0x972680, 'Spikes', 'まきびし'),
    (0x972B00, 'Spark', 'スパーク'),
    (0x9731C0, 'Moonlight', 'つきのひかり'),
    (0x9736C0, 'Swallow', 'のみこむ'),
    (0x973BC0, 'Superpower', 'ばかぢから'),
    (0x973EC0, 'Grudge', 'おんねん'),
    (0x974BC0, 'Bounce', 'とびはねる'),
    (0x97C800, 'Thunderclap', 'じんらい'),
    (0xFABF18, 'Store', 'あずける'),   # そだてやの メニュー（かんたん会話の「おみせ」がついていた）
    (0xFAD86C, 'Store', 'あずける'),
    (0x123E894, 'Sun', 'にち'),   # メニューの とけいの曜日（名前の置きかえで「たいよう」になっていた）
    (0xF96990, 'Fresh Water{FC 13 48}¥200', 'おいしいみず{FC 13 48}200円'),   # じどうはんばいき
    (0xF96998, 'Soda Pop{FC 13 48}¥300', 'サイコソーダ{FC 13 48}300円'),
    (0xF969A0, 'Lemonade{FC 13 48}¥350', 'ミックスオレ{FC 13 48}350円'),
    (0xF95D00, 'Fresh Water{FC 13 57}{FC 06 00}¥200', 'おいしいみず{FC 13 57}{FC 06 00}200円'),
    (0xF95D08, 'Soda Pop{FC 13 57}{FC 06 00}¥300', 'サイコソーダ{FC 13 57}{FC 06 00}300円'),
    (0xF95D10, 'Lemonade{FC 13 57}{FC 06 00}¥350', 'ミックスオレ{FC 13 57}{FC 06 00}350円'),
    # multichoice の 表の中だけから 指される文（reach.py --missing の 4) で 見つけた。work/final_f.md F1・F2）
    # 0x73 ハナダの じてんしゃや（日本版ファイアレッドと 同じ「じてんしゃ　１００００００円」。区切りの「,」は 日本語の字で「.」に見える）
    (0xF95FB8, 'Bicycle{FC 13 49}{FC 06 00}¥1,000,000', 'じてんしゃ{FC 13 30}{FC 06 00}1000000円'),
    # 0x84 ファイアレッドの コイン売り（Journey の 係の人は 0x31 を使う。そろえて 訳しておく）
    (0xF95D40, '{FC 06 00} 50 Coins{FC 13 45}¥1,000', '{FC 06 00} 50コイン{FC 13 45}1000円'),
    (0xF95D48, '{FC 06 00}500 Coins{FC 13 40}¥10,000', '{FC 06 00}500コイン{FC 13 40}10000円'),
    # エレベーターの かい（日本版ファイアレッドと 同じ「B1かい」「5かい」）：えらぶ窓 0x83（タマムシデパート）・
    # 0x8E（ロケットだんの アジト）・0x95 と、エレベーターの「いまは」の窓の 表（sFloorNamePointers 0x6FF474〜）
    (0xF95D58, '5F', '5かい'), (0xF95D60, '4F', '4かい'), (0xF95D68, '3F', '3かい'),
    (0xF95D70, '2F', '2かい'), (0xF95D78, '1F', '1かい'),
    (0xF95C24, 'B1f', 'B1かい'), (0xF95C2C, 'B2f', 'B2かい'), (0xF95C34, 'B4f', 'B4かい'),
    (0xF95B7C, 'B1f', 'B1かい'),
    (0x6FF474, 'B4f', 'B4かい'), (0x6FF478, 'B3f', 'B3かい'), (0x6FF47C, 'B2f', 'B2かい'), (0x6FF480, 'B1f', 'B1かい'),
    (0x6FF484, '1F', '1かい'), (0x6FF488, '2F', '2かい'), (0x6FF48C, '3F', '3かい'), (0x6FF490, '4F', '4かい'),
    (0x6FF494, '5F', '5かい'), (0x6FF498, '6F', '6かい'), (0x6FF49C, '7F', '7かい'), (0x6FF4A0, '8F', '8かい'),
    (0x6FF4A4, '9F', '9かい'), (0x6FF4A8, '10F', '10かい'), (0x6FF4AC, '11F', '11かい'),
    (0x8C91C8, 'Iron', 'ブロムヘキシン'),   # 道具の名前（前が FF でないので取り出しから外れていた）
    # 道具の名前で、ほかの種類（わざ・ずかんの分類）と同じ英語なので辞書の置きかえから外れていたもの
    (0x8CDFC8, 'Metronome', 'メトロノーム'),
    (0x8CDFF8, 'Iron Ball', 'くろいてっきゅう'),
    (0x8D0C98, 'オカキクケ Case', 'ポロックケース'),
    (0x6FFE58, 'Forestbadge', 'フォレストバッジ'),   # バッジの名前（Journey で足されたもの）
    (0xF954A8, 'Forestbadge', 'フォレストバッジ'),
    (0xF993E4, 'Buy', 'かう'),          # ショップのメニュー
    (0xF993FC, 'Buy', 'かう'),
    (0xF993EC, 'Sell', 'うる'),
    (0x964730, 'Speed', 'すばやさ'),      # 能力の名前の表（Max. HP・Attack…）の 6 つめ
    (0xFA7C1C, 'Camomons Battle', 'カモモンズバトル'),
    (0xFAD89C, 'Give', 'あげる'),
    (0xFAD8A0, 'Give', 'あげる'),
    (0x9801D8, 'Friend', 'ともだち'),
]


def patch_shop_money(r, alloc_raw, tw):
    """ショップの左上の「MONEY」（32x8 のスプライト、0xFA9AB8。v1.0.1 は 0x10790F8）を「おかね」に"""
    import sprite_text as S

    def edit(buf):
        px = S.get(buf, 0, 4, 1)
        for row in px:
            row[:] = [0] * len(row)
        S.text(px, r.d, list(enc('おかね')), 2, 31, 0, 7, -3, 5, None, adv=9)  # かげをつけると字がつぶれる
        S.put(buf, 0, 4, 1, px)
    return S.replace(r, alloc_raw, tw, 0xFA9AB8, 128, edit)


def patch_ptr_auto(r, tw, tr):
    """4 バイトそろえのポインタ（表・プログラムの定数）が指す英語の文で、訳があるのにまだ英語のもの → 日本語へ付けかえる"""
    import numpy as np
    d0 = open(SRC, 'rb').read()
    a = np.frombuffer(d0[:len(d0) // 4 * 4], dtype=np.uint32)
    idx = np.nonzero((a > 0x08000000 + PROG_END) & (a < 0x0A000000))[0]
    done = {}
    n = 0
    from textwriter import map_header_slots
    import script_guard
    bad = map_header_slots(d0)
    sbad, sptr = script_guard.bad_slots(bytes(d0)), script_guard.ptr_slots(bytes(d0))
    for i in idx.tolist():
        slot = i * 4
        if slot in bad or not script_guard.slot_ok(slot, sbad, sptr):
            continue
        v = int(a[i])
        if struct.unpack_from('<I', r.d, slot)[0] != v:
            continue
        t = v - 0x08000000
        e = d0.find(b'\xff', t, t + 400)
        if e < 0 or e - t < 4 or bytes(r.d[t:e]) != d0[t:e]:
            continue
        en = dec(d0[t:e])
        j = tr.get(en)
        if j is None or j == en:
            continue
        if t not in done:
            done[t] = tw.alloc(enc(j))
        r.put(slot, struct.pack('<I', 0x08000000 + done[t]))
        n += 1
    return n


def patch_trainer_names(r):
    """トレーナーの名前（11 バイト）をカタカナに。
    Journey の表 0x543F3C（300 件）は tr/trainer_names.txt、FR の表 0x58F68C（674 件）は tr/trainer_names_fr.txt、
    もようがえの名前 0x5B2095（121 件）は tr/decor_names.txt（v1.0.1 は 0xC41940・0xB6556C・0xA880AD）"""
    n = 0
    assert dec(r.src[0x543F3C:0x543F41]) == 'Brady' and dec(r.src[0x58F68C:0x58F68E]) == 'Ph' \
        and dec(r.src[0x5B2095:0x5B209F]) == 'Small desk'
    for fn, base, cnt, stride, room in (('trainer_names.txt', 0x543F3C, 300, 52, 11), ('trainer_names_fr.txt', 0x58F68C, 674, 52, 11),
                                        ('decor_names.txt', 0x5B2095, 121, 0x28, 16)):
        M = {}
        for l in open(os.path.join(ROOT, 'tr', fn), encoding='utf-8').read().split('\n'):
            if '=' in l and not l.startswith('#'):
                k, v = l.split('=', 1)
                M[k] = v
        for i in range(cnt):
            p = base + stride * i
            e = r.d.find(b'\xff', p, p + room)
            if e < 0:
                continue
            en = dec(bytes(r.d[p:e]))
            if en in M:
                j = enc(M[en])
                assert len(j) <= room - 1, en
                r.put(p, j + b'\xff' * (room - len(j)))
                n += 1
    return n


def patch_ptr_text(r, tw):
    for slot, en, jp in PTR_TEXT:
        # 英語版（v1.0.4）でこの場所が その英語の文を指していること（場所の まちがいを見のがさない）
        v0 = struct.unpack_from('<I', r.src, slot)[0] - 0x08000000
        assert slot % 4 == 0 and bytes(r.src[v0:v0 + len(enc(en)) + 1]) == enc(en) + b'\xff', ('PTR_TEXT', hex(slot), en)
        r.put(slot, struct.pack('<I', 0x08000000 + tw.alloc(enc(jp))))


def patch_inplace(r):
    for off, en, jp, *room in INPLACE:
        e = enc(en)
        j = enc(jp)
        size = room[0] if room else len(e)
        assert len(j) <= size, jp
        # 英語版（v1.0.4）でこの場所が その英語であること（場所の まちがいを見のがさない）
        assert bytes(r.src[off:off + len(e)]) == e, ('INPLACE', hex(off), en, dec(r.src[off:off + len(e)]))
        if bytes(r.d[off:off + len(e)]) != e:
            if bytes(r.d[off:off + len(j)]) != j:
                print('INPLACE とばした', hex(off), en)
            continue        # 文章の差しかえですでに日本語になっている
        r.put(off, j + b'\xff' * (size - len(j)), e)

# かんたん会話の単語で、英語のまま残っていたもの（1文字の「I」「A」など取り出しから外れたもの）
EC_WORDS = {0x42A: 'シンクロ', 0x44D: 'ひらいしん', 0x44E: 'ふくがん', 0x459: 'ポケルス', 0x602: 'いちばん',
            0xA01: 'わたし', 0xA1E: 'かれは', 0xA27: 'わたしに', 0xA29: 'わたしは', 0xA2A: 'わたしが',
            0xA31: 'それは', 0xA3F: 'わたしたちに', 0xA41: 'わたしたちは', 0xA43: 'わたしたちが',
            0xC09: 'あらら', 0xC1B: 'おいおいおい', 0xE0C: 'ケース', 0xE31: 'まるで', 0x1005: 'そうなの？',
            0x1020: 'ひとつの', 0x1A25: 'パソコン'}


def patch_desc2(r, tw):
    """道具の説明を 2 行に入るように（バッグ・ショップの説明の窓は 2 行・1 行 かな 14 字まで。tr/desc2.tsv）"""
    path = os.path.join(ROOT, 'tr', 'desc2.tsv')
    n = 0
    for line in open(path, encoding='utf-8'):
        if not line.strip() or line.startswith('#'):
            continue
        iid, en, jp = line.rstrip('\n').split('\t')[:3]
        slot = ITEMS_0 - 8 + 0x30 * int(iid)       # 0x8C8530 ＋ 0x30 × 番号（v1.0.1 は 0xAAE978）
        v = struct.unpack_from('<I', r.src, slot)[0]
        assert 0x08000000 <= v < 0x0A000000 and dec(r.src[v - 0x08000000:v - 0x08000000 + 400].split(b'\xff')[0]).lower() \
            .replace('オカキクケ', '{pokeblock}') == en.lower(), ('desc2', iid, en)
        r.put(slot, struct.pack('<I', 0x08000000 + tw.alloc(enc(jp))))
        n += 1
    return n


def patch_move_desc2(r, tw):
    """わざの説明を 2 行に入るように（つよさの画面のわざの説明は 2 行・最大幅 136px。tr/move_desc2.tsv）"""
    n = 0
    for line in open(os.path.join(ROOT, 'tr', 'move_desc2.tsv'), encoding='utf-8'):
        if not line.strip() or line.startswith('#'):
            continue
        mid, en, jp = line.rstrip('\n').split('\t')[:3]
        slot = 0x96F6C4 + 0x40 * int(mid)          # gMovesInfo の説明（+4、0x40 おき。v1.0.1 は 0xB1FD60）
        v = struct.unpack_from('<I', r.src, slot)[0]
        assert 0x08000000 <= v < 0x0A000000 and dec(r.src[v - 0x08000000:v - 0x08000000 + 400].split(b'\xff')[0]) == en, \
            ('move_desc2', mid, en)
        r.put(slot, struct.pack('<I', 0x08000000 + tw.alloc(enc(jp))))
        n += 1
    return n


# お金のまど（Journey v1.0.4 の PrintMoneyAmount 0x1B80B8：自動はんばいき・ショップ・PC など共通。v1.0.1 は 0x2EB240）
# 英語版は「(8-けた数) 個の空白（CHAR_SPACER。font で 0x00 にしている）+ ¥ + 数字」を x から書いて右寄せにしている
# （英語の小さい字は 空白も ¥ も数字も 幅 6 なので、右はしが x+54 にそろう）。
# 日本語では 空白（0x00）が日本語の字の幅 8、「円」も日本語の字なので、
# 空白 4 個で 8 ドットずれて、最後の数字がまどの右はしで切れ、「円」は外に出る。
# → 空白でうめるのをやめ、x = (もとの x + 54) − GetStringWidth(1, 文字列, 0) で右寄せにする。
#   （このまどの字体は 1（FONT_NORMAL の幅表：数字 6・円 8）。9 けた以上の道も 0x275990 に字体 1・幅 54 を渡している）
#   v1.0.4 の 8 けた以下の道：0x1B8136 subs r3,r4,#3 ; 0x1B8138 mov r9,r3 ; cmp r4,#2 ; beq（空白なし）；
#   ldr r3,=gStringVar4 ; … memset(gStringVar4, 0x77, r4-2) ; StringExpandPlaceholders(gStringVar4 + r4 - 2, "¥{FD 02}")
#   → 0x1B8138 からの 8 バイトをフックして、空白なしで StringExpandPlaceholders(gStringVar4, "¥{FD 02}") をし、
#     x（r6）を右寄せの位置にして 0x1B8158（AddTextPrinterParameterized の組み立て。r10 = 文字列）へもどる。
#   9 けた以上の道（0x275990 で切りつめ）はそのまま。
def patch_money_box(r):
    MONEY_LIT = 0x1B81A8                        # "¥{FD 02}"（0x08FA7100）を持つ定数
    STRVAR4_LIT = 0x1B81A4                      # gStringVar4（0x0203B96C）を持つ定数
    assert struct.unpack_from('<I', r.src, MONEY_LIT)[0] == 0x08FA7100
    assert struct.unpack_from('<I', r.src, STRVAR4_LIT)[0] == 0x0203B96C
    assert r.src[0x1B8136:0x1B8138] == b'\xe3\x1e' and r.src[0x1B8158:0x1B815C] == b'\x00\x23\x02\x93'
    money = struct.unpack_from('<I', r.d, MONEY_LIT)[0]     # 文章の差しかえで付けかわっていれば その先
    r.hook(0x1B8138, bytes.fromhex('9946022c27d0194b'), '''
        ldr r0, =0x0203B96C
        mov r10, r0
        ldr r1, =MONEY
        ldr r3, =0x0823FE81
        bl 9f
        movs r0, #1
        mov r1, r10
        movs r2, #0
        ldr r3, =0x08275225
        bl 9f
        adds r6, #54
        subs r6, r6, r0
        lsls r6, r6, #24
        lsrs r6, r6, #24
        ldr r3, =0x081B8159
        bx r3
    9:
        bx r3
        .ltorg
    '''.replace('MONEY', '0x%08X' % money))


def patch_easychat(r, tw):
    """かんたん会話の決まった文（バトルフロンティア・テント・トレーナータワーなどのトレーナーのせりふ）。
    英語の単語を並べただけでは日本語にならないので、6 語の並び（tr/easychat.tsv）が同じなら、
    ConvertEasyChatWordsToString（v1.0.4 は 0x8136F54。v1.0.1 は 0x81568E4）で日本語の文をそのまま写す。"""
    EC_GROUPS = 0x5C02A8        # gEasyChatGroups（12 バイトおき、+4 が単語の表。v1.0.1 は 0xD20AF8）
    for w, jp in EC_WORDS.items():
        g, i = w >> 9, w & 511
        wd = struct.unpack_from('<I', r.src, EC_GROUPS + 12 * g + 4)[0] - 0x08000000
        assert 0 < wd < len(r.src) and struct.unpack_from('<I', r.src, wd + 12 * i)[0] >> 24 in (8, 9), hex(w)
        r.put(wd + 12 * i, struct.pack('<I', 0x08000000 + tw.alloc(enc(jp))))
    path = os.path.join(ROOT, 'tr', 'easychat.tsv')
    if not os.path.exists(path):
        return 0
    rows = []
    for line in open(path, encoding='utf-8'):
        if not line.strip() or line.startswith('#'):
            continue
        key, l1, l2 = (line.rstrip('\n').split('\t') + ['', ''])[:3]
        words = [int(x, 16) for x in key.split()]
        assert len(words) == 6, key
        jp = l1 + ('\\n' + l2 if l2 else '')
        rows.append((words, tw.alloc(enc(jp))))
    tbl = bytearray()
    for words, o in rows:
        tbl += struct.pack('<6HI', *words, 0x08000000 + o)
    toff = r.code
    r.put(toff, bytes(tbl))
    r.code = (toff + len(tbl) + 3) & ~3
    # 入口（0x136F54。v1.0.1 の 0x1568E4 と同じバイト）の r0〜r3 は引数なので r3 を使う r.hook は使えない。r4 で飛ぶ形を 12 バイトで書く
    stub = r.add_code('''
        push {r0, r1, r2, r3}
        muls r2, r3
        cmp r2, #6
        bne 8f
        ldr r4, =TABLE
        ldr r5, =TABLE_END
1:
        cmp r4, r5
        bhs 8f
        movs r6, #0
2:
        ldrh r2, [r1, r6]
        ldrh r3, [r4, r6]
        cmp r2, r3
        bne 3f
        adds r6, #2
        cmp r6, #12
        bne 2b
        ldr r4, [r4, #12]
4:
        ldrb r2, [r4]
        strb r2, [r0]
        cmp r2, #0xFF
        beq 5f
        adds r4, #1
        adds r0, #1
        b 4b
5:
        add sp, #16
        pop {r4, r5, r6, r7}
        pop {r1}
        bx r1
3:
        adds r4, #16
        b 1b
8:
        pop {r0, r1, r2, r3}
        mov lr, r11
        mov r7, r10
        mov r6, r9
        mov r5, r8
        push {r5, r6, r7, lr}
        ldr r4, =0x08136F61
        bx r4
        .ltorg
    '''.replace('TABLE_END', '0x%X' % (0x08000000 + toff + len(tbl))).replace('TABLE', '0x%X' % (0x08000000 + toff)))
    assert r.src[0x136F60:0x136F64] == bytes.fromhex('1204120c')     # 0x136F60（もどり先）の命令
    r.put(0x136F54, assemble('push {r4, r5, r6, r7, lr}\nldr r4, [pc, #4]\nbx r4\nnop\n.word 0x%X' % (0x08000000 + stub + 1), 0x136F54),
          bytes.fromhex('f0b5de4657464e464546e0b5'))
    return len(rows)


def patch_lv_literals(r, tw):
    """「{LV}」だけの文（34 FF）を StringCopy している所（v1.0.1 では strh 0xFF34 で書いていた所）の定数を、
    日本語フォントの Lv（F9 05 FF）へ付けかえる。0x34 は日本語の字では「ゃ」。
    1 文字の文は TextWriter の取り出しから外れるので、ここで直す。プログラムの定数（PROG_END より前）だけ。
      0x2469D8 バッグの手持ち、0x252FA8 手持ちの画面、0x26C70C（v1.0.1 の 0x2AD070）、0x11B1DC（v1.0.1 の 0x13EE08）"""
    import numpy as np
    a = np.frombuffer(r.src[:PROG_END // 4 * 4], dtype=np.uint32)
    lv = None
    n = 0
    targets = set()
    i = r.src.find(b'\x34\xff')
    while i >= 0:
        if r.src[i - 1] in (0x00, 0xFF):
            targets.add(i)
        i = r.src.find(b'\x34\xff', i + 1)
    for t in sorted(targets):
        for k in np.nonzero(a == 0x08000000 + t)[0].tolist():
            slot = k * 4
            if lv is None:
                lv = tw.alloc(b'\xf9\x05')
            r.put(slot, struct.pack('<I', 0x08000000 + lv), struct.pack('<I', 0x08000000 + t))
            n += 1
    assert n >= 4, n
    return n


def patch_battle_first_chars(r):
    """BattleStringExpand（0x94xxx〜0x95xxx）：{FD 3B} などの「Your」「the opposing」「Opposing」「Ally」を写すとき、
    1 字目を命令（movs r3,#字 ; ldr r2,=文 ; str r3,[sp,#4]）で作り、2 字目から文を写している（0x94FF2 の写す所）。
    文が日本語になったので、1 字目を「いまの文」の 1 字目にする（v1.0.1 では 5 か所を 0x01（あ）に決めうちしていた）"""
    n = 0
    for a in range(0x94E00, 0x95C00, 2):
        h = r.src[a] | r.src[a + 1] << 8
        if h & 0xFF00 != 0x2300:
            continue
        h2 = r.src[a + 2] | r.src[a + 3] << 8
        if h2 & 0xF800 != 0x4800 or (r.src[a + 4] | r.src[a + 5] << 8) != 0x9301:
            continue
        lit = ((a + 2 + 4) & ~3) + (h2 & 0xFF) * 4
        v0 = struct.unpack_from('<I', r.src, lit)[0] - 0x08000000
        if not (0 < v0 < len(r.src)) or r.src[v0] != h & 0xFF:
            continue
        v = struct.unpack_from('<I', r.d, lit)[0] - 0x08000000
        c = r.d[v]
        if c != r.d[a] and c != 0xFF:
            r.put(a, bytes([c]), bytes([h & 0xFF]))
            n += 1
    return n


def main():
    r = Rom(open(SRC, 'rb').read())
    if zlib.crc32(r.d) != SRC_CRC:
        raise SystemExit('roms/journey_v104.gba が Journey v1.0.4（CRC32 %08X）ではない' % SRC_CRC)
    free_trainer_slide_table(r)
    if step('font'):
        patch_japanese_font(r)
        if step('status_icon_fix'):
            # じょうたい いじょうの しるし（F9 19〜1E）は 英語の 字体 16 の 絵で 描く（tools_ja/status_icon_fix.py）
            import status_icon_fix
            status_icon_fix.patch(r)
    tw = TextWriter(r, DATA_BASE, DATA_END)
    r.free = tw.free

    def spill_code(n, align):          # データの領域が足りないとき：プログラムの領域から
        o = (r.code + align - 1) & ~(align - 1)
        if o + n > CODE_END:
            return None
        r.code = (o + n + 3) & ~3
        return o

    def spill_data(n, align):          # プログラムの領域が足りないとき：データの領域から
        o = (tw.pos + align - 1) & ~(align - 1)
        if o + n > DATA_END:
            return None
        tw.pos = o + n
        return o
    tw.spill, r.spill = spill_code, spill_data
    missing = []
    n = n2 = 0
    if step('names'):
        n = patch_names(r, tw, *load_names(), missing)
    tr_all = load_tr()
    if step('speaker'):
        tr_all = strip_speaker(tr_all)
    if step('text'):
        n2 = patch_text(tw, tr_all)
    if step('lv'):
        # 「Lv」の字（0x34）は日本語の字では「ゃ」。文の頭の 0x34 は F9 05（日本語フォントの Lv）にする
        nlv = 0
        for t in list(tw.starts):
            e = r.d.find(b'\xff', t, t + 200)
            if e > t and r.d[t] == 0x34 and (e == t + 1 or r.d[t + 1] in (0xFD, 0xFC, 0xF9, 0xB0) or 0xA1 <= r.d[t + 1] <= 0xAA):
                tw.replace(t, b'\xf9\x05' + bytes(r.d[t + 1:e]))
                nlv += 1
        print('Lv の字 %d か所' % nlv)
        print('「{LV}」だけの文を写す所 %d か所' % patch_lv_literals(r, tw))
    if step('inplace'):
        patch_inplace(r)
    if step('trainer_names'):
        print('トレーナーの名前 %d 人' % patch_trainer_names(r))
    if step('ptr_text'):
        patch_ptr_text(r, tw)
    if step('reach_fixes'):
        import reach_fixes      # 画面に出るのに英語・ちがう訳のままだった短い文（表のポインタごと）
        print('表のポインタごとの訳（reach_fixes）%d か所' % reach_fixes.apply(r, tw))
    if step('ptr_auto'):
        print('表から指される文（自動）%d か所' % patch_ptr_auto(r, tw, tr_all))
    if step('item_plural'):
        patch_item_plural(r)
    if step('easychat'):
        print('かんたん会話の文 %d' % patch_easychat(r, tw))
    if step('desc2'):
        print('道具の説明（2 行） %d' % patch_desc2(r, tw))
    if step('move_desc2'):
        print('わざの説明（2 行） %d' % patch_move_desc2(r, tw))
    if step('money_box'):
        patch_money_box(r)
    if step('battle_your'):
        # たたかいの {FD 3B}（Your / your / The opposing）：0x530488「Your」（BattleStringExpand 0x95248 の文。
        # v1.0.1 は 0x11AB468）はほかの「Your」の訳（おまえの）でうまっているので、ここだけ「あなた」に
        assert r.src[0x530488:0x53048D] == enc('Your') + b'\xff'
        r.put(0x530488, enc('あなた') + b'\xff' * 2)
        # 1 字目を命令で作っている所を、日本語の文の 1 字目にする
        print('たたかいの文の 1 字目 %d か所' % patch_battle_first_chars(r))
    if step('ability_bar'):
        # たたかいの とくせいの帯（0xF8332 から）：StringAppend(名前, "’") のあと、名前の最後が s でなければ "s" を足す。
        # "’" の定数（0xF83D0 → 0x08457B3F）を「の」の文へ付けかえ、s を足さない（cmp r7,#0xcd → b 0xF8354）
        assert struct.unpack_from('<I', r.src, 0xF83D0)[0] == 0x08457B3F and r.src[0x457B3F:0x457B41] == b'\xb4\xff'
        r.put(0xF83D0, struct.pack('<I', 0x08000000 + tw.alloc(enc('の'))))
        r.put(0xF834C, b'\x02\xe0', b'\xcd\x2f')
        # 帯の 2 行（AddTextPrinterParameterized4 0x2731C8、字体 14 → 日本語の FONT_SMALL）。英語の字体 14 はふちどりの字なので、
        # 2 行目（とくせいの名前）が帯の線（スプライトの 18・25 行目）の上でも読めるが、日本語の字はふちがなく 帯の線が字に重なる。
        # 英語のように 背景は すけたままで ふちどりの字にする（tools_ja/ability_outline.py）：
        # ふちの色（色の 語 0x567AE8 = 背景 0・字 1・かげ 2 の 2）で 上下左右に 1 ドット ずらして 4 回 描いてから、
        # もとの色で 描く。ふちが 帯の線に かからないよう 1 行目の y を 0 → 1、2 行目を 11 → 13 に（1〜12・13〜24）
        import ability_outline
        ability_outline.patch(r, alloc_raw, tw)
        # 字体 12・13 で 入らない 説明（とくせいの説明など）は 小さい字（11）で 出す（tools_ja/desc_fit.py）
        import desc_fit
        desc_fit.patch(r, tw, enc, dec)
    import naming_kb, naming_labels
    if step('naming_labels'):
        naming_labels.patch(r)
    if step('naming_kb'):
        naming_kb.patch(r, lambda b: tw.alloc(b[:-1]) if b.endswith(b'\xff') else alloc_raw(tw, b))
    nf, left = 0, []
    if step('inline_first_char'):
        nf, left = patch_inline_first_char(r, tw)
    if step('type_icons'):
        import type_icons
        print('タイプの絵 （指している所 %d）' % type_icons.patch(r, enc, alloc_raw, tw))
    if step('status_icon_party'):
        # てもちの 画面の じょうたいの しるし（どく・まひ … しもやけ・ポケルス・ひんし）を 日本語に（tools_ja/status_icon_fix.py）
        import status_icon_fix
        print('てもちの じょうたいの しるし （指している所 %d）' % status_icon_fix.patch_party(r, alloc_raw, tw))
    if step('dex_tabs'):
        import dex_tabs
        print('ずかんの見出し （指している所 %d、足した字の絵 %d）' % dex_tabs.patch(r, enc, alloc_raw, tw))
    if step('dex_gfx'):
        import dex_gfx
        print('ずかんの一覧の下 （指している所 %d、足した字の絵 %d）' % dex_gfx.patch_bg(r, enc, alloc_raw, tw))
        print('ずかんのけんさく （指している所 %d、足した字の絵 %d）' % dex_gfx.patch_search(r, enc, alloc_raw, tw))
        print('ずかんの絵 （指している所 %d）' % dex_gfx.patch(r, enc, alloc_raw, tw))
    if step('more_gfx'):
        import more_gfx
        print('たたかい・ボックス・おかねのまど の絵の英語 （指している所 %d）' % more_gfx.patch(r, enc, alloc_raw, tw))
    if step('bag_gfx'):
        import bag_gfx
        print('バッグの SEL INFO・てもちの画面の長いわざの名前・小さいョ （%d）' % bag_gfx.patch(r, enc, alloc_raw, tw))
    if step('party_ability_gfx'):
        import party_ability_gfx
        print('たたかいの てもちの画面の Ability （指している所 %d）' % party_ability_gfx.patch(r, enc, alloc_raw, tw))
    if step('shop_money'):
        print('ショップの MONEY （指している所 %d）' % patch_shop_money(r, alloc_raw, tw))
    if step('summary_labels'):
        import summary_labels
        print('能力の画面の見出し 字の絵 %d 枚（飛び先 %X、呼び出し %d か所）' % summary_labels.patch(r, tw, enc, alloc_raw))
    if step('inline_strcat'):
        print('文のつなげ（1文字目が命令）%d か所' % patch_inline_strcat(r))
    if step('inline_strcat_adds'):
        print('文のつなげ（空白のあと adds）%d か所' % patch_inline_strcat_adds(r))
    if step('dex_metric'):
        # ずかんの高さ・重さ：Journey は設定（セーブの +0x1586 が 0x4F31、+0x158A の 0x30 が 0）のときだけメートル法。
        # 日本版はメートル法なので、設定にかかわらずメートル法にする（比べる所を消し、文字の位置 0 から書く）
        # v1.0.4 は 高さ 0x1D9CF4・重さ 0x1D9E10 の関数が「設定（0x180354(10)）が 1 ならヤード・ポンド」で、
        # メートル法の道は文字の位置 0 から書く。その beq を消す
        r.put(0x1D9D0A, b'\xc0\x46', b'\x15\xd0')          # 高さ：beq → nop
        r.put(0x1D9E1E, b'\xc0\x46', b'\x15\xd0')          # 重さ：beq → nop
        r.put(0x1D9E3A, b'\xff\x22', b'\x2e\x3a')          # 「kg.」の「.」をやめる（subs r2,#0x2E → movs r2,#0xFF）
    if step('dex_evo_lv'):
        # ずかんの進化の「{LV}{UP_ARROW}」（日本語では「ゃル」）→ 日本語フォントの Lv
        r.put(0x478DDD, b'\xf9\x05', b'\x34\x79')          # v1.0.1 は 0x513129
    if step('dex_category'):
        # ずかんの分類「たね ポケモン」→「たねポケモン」（CopyMonCategoryText 0x185F24：StringCopy(分類) のあと
        # 空白を書き adds r0,#1 して StringCopy("Pokémon")。その adds r0,#1 を消す。v1.0.1 は 0x1ADD7E の adds r1,#1）
        r.put(0x185F3E, b'\xc0\x46', b'\x01\x30')
    print('最初の1文字を命令に書きこんでいる所 %d か所（直せない %s）' % (nf, left[:10]))
    import json
    json.dump(missing, open(os.path.join(ROOT, 'work', 'missing.json'), 'w'), ensure_ascii=False, indent=0)
    print('名前・説明 %d 件（見つからない %d 件 → work/missing.json）、文章 %d 件、あき領域 %X まで' % (n, len(missing), n2, tw.pos))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    if step('script_guard'):
        # 最後の安全網：スクリプトの命令のバイト（本物のポインタの引数でない所）が変わっていたら英語版にもどす
        import script_guard
        for o, jp, en in script_guard.restore(r.d, r.src, script_guard.bad_slots(r.src)):
            print('スクリプトを戻した %07X %02X→%02X' % (o, jp, en))
    if step('battle_fixes'):
        # わざの画面の こうかの しるし（◎○△×）・トレーナーのポケモンの性格値を英語版と同じに
        import battle_fixes
        print('たたかいの直し %s' % (battle_fixes.patch(r, enc, alloc_raw, tw),))
    if step('dex_fixes'):
        import dex_fixes
        print('ずかん・トロフィー・M-INFO などの表示の直し %d' % dex_fixes.patch(r, enc, alloc_raw, tw))
    if step('summary_fixes'):
        import summary_fixes
        print('能力の画面・ボックス・トレーナーカード・でんどういり の直し %d' % summary_fixes.patch(r, enc, alloc_raw, tw))
    if step('form_fixes'):
        import form_fixes
        print('ずかんの すがた・コンテストわざの見出しの直し %d' % form_fixes.patch(r, enc, alloc_raw, tw))
    if step('summary_fixes2'):
        import summary_fixes2
        print('能力の画面の Exp.・Sheen・コンテストの部門・コンテストわざの説明の直し %d' % summary_fixes2.patch(r, enc, alloc_raw, tw))
    if step('summary_fixes3'):
        import summary_fixes3
        print('能力の画面の わざの PP・下の帯の直し %d' % summary_fixes3.patch(r, enc, alloc_raw, tw))
    if step('dexnav_fixes'):
        import dexnav_fixes
        print('ポケトレ・たたかいの じょうほうの画面の直し %d' % dexnav_fixes.patch(r, enc, alloc_raw, tw))
    if step('misc_fixes'):
        import misc_fixes
        print('クラフト・わざを おもいださせる画面・ずかんの種族値・ボックスの小さいまど の直し %d' % misc_fixes.patch(r, enc, alloc_raw, tw))
    if step('final_fixes'):
        import final_fixes
        print('たたかいの じょうほうの画面の「+」の直し %d' % final_fixes.patch(r, enc, alloc_raw, tw))
    if step('bag_info_fixes'):
        import bag_info_fixes
        print('バッグの SELECT の じょうほう（きのみ・わざマシン）と「?????」の ポインタの直し %d' % bag_info_fixes.patch(r, enc, alloc_raw, tw))
    if step('play_b_fixes'):
        import play_b_fixes
        print('ゲーム内こうかんの名前・アンカーで読まれる文・コインの ねだんの区切り の直し %d' % play_b_fixes.patch(r, enc))
    if step('reclaim'):
        # ここまでで 日本語化（文・絵・直し）が終わった。使わなくなった英語の文の所を、このあとの v1.0.5 の機能に使う
        reclaim_space(r, tw)
    if step('v105_data'):
        # v1.0.5 の機能のうち、データ・スクリプトだけで足せるもの
        import v105_data
        print('v1.0.5 の機能（データ・スクリプト） %d' % v105_data.patch(r, enc, alloc_raw, tw))
    if step('v105_code'):
        # v1.0.5 の機能と不具合の直しのうち、プログラムを足すもの
        import v105_code
        print('v1.0.5 の機能・直し（プログラム） %d' % v105_code.patch(r, enc, alloc_raw, tw))
    if step('v105_wild'):
        import v105_wild; print('v1.0.5 の せってい「やせい しゅつげん」の オフ（ふつうの野生が でる） %d' % v105_wild.patch(r, enc, alloc_raw, tw))
    if step('v105_fly'):
        import v105_fly; print('v1.0.5 の そらをとぶ（てもちからも Journey の地図） %d' % v105_fly.patch(r, enc, alloc_raw, tw))
    if step('v105_gacha'):
        import v105_gacha; print('v1.0.5 の ゲームコーナーの くじ・けいひん %d' % v105_gacha.patch(r, enc, alloc_raw, tw))
    if step('v105_battle'):
        # v1.0.5 の たたかいの直し・機能（きずなへんげ・カモモンズ・Stat Editor の見出し）
        import v105_battle
        print('v1.0.5 の たたかい・Stat Editor %d' % v105_battle.patch(r, enc, alloc_raw, tw))
    if step('v105_save'):
        # v1.0.5 の機能のうち、セーブの作りが変わるもの（ボックス 21・バッグ 220・わざマシン 226 と古いセーブの移しかえ）
        import v105_save
        print('v1.0.5 の機能（セーブ） %d' % v105_save.patch(r, enc, alloc_raw, tw))
    if step('v105_ui'):
        # v1.0.5 の画面の作りかえ（STARTメニュー・Journey Summary・殿堂入り・さかさ進化・そらをとぶの一覧）
        import v105_ui
        print('v1.0.5 の機能（画面） %d' % v105_ui.patch(r, enc, alloc_raw, tw))
    if step('nover'):
        # 版の表示を消す（タイトル画面の右下の「V1.0.4」の絵）
        import nover
        print('版の表示を消す %d' % nover.patch(r, alloc_raw, tw))
    if step('title_logo'):
        # タイトル画面の「Pokémon」の ロゴを 日本版 ファイアレッドの「ポケットモンスター」に（「JOURNEY」は そのまま）
        import title_logo
        print('タイトル画面の ロゴ（文字 %d）' % title_logo.patch(r, alloc_raw, tw))
    if step('final_a_fixes'):
        # 最終チェック A の直し（おやの ID・上の帯の ニックネームの位置、ショップの バッジの ルール（v1.0.5）、ずかんの わざの一覧（v1.0.5）・わざマシンの なまえ、「Leaf」）
        import final_a_fixes
        print('最終チェック A の直し %d' % final_a_fixes.patch(r, enc, alloc_raw, tw))
    if step('box_info_fix'):
        import box_info_fix; print('ボックスの START の窓の ニックネーム（8 文字から 切れる） %d' % box_info_fix.patch(r))
    if step('orig_fixes'):
        import orig_fixes; print('もとの Journey の不具合の直し（5ばんどうろの そだてやの レベル・ねだん） %d' % orig_fixes.patch(r, enc, alloc_raw, tw))
    if step('kit_a'):
        # ファイアレッド改良パッチ（キット）の機能：わざを覚える・忘れる・進化のまわり
        import kit_a
        print('キットの機能（kit_a） %d' % kit_a.patch(r, enc, alloc_raw, tw))
    if step('kit_b'):
        # ファイアレッド改良パッチ（キット）の機能：かせき・そだてや・つり・サファリ
        import kit_b
        print('キットの機能（kit_b） %d' % kit_b.patch(r, enc, alloc_raw, tw))
    if step('kit_c'):
        # ファイアレッド改良パッチ（キット）の機能：ニックネーム・むげんスプレー・ランニングシューズ
        import kit_c
        print('キットの機能（kit_c） %d' % kit_c.patch(r, enc, alloc_raw, tw))
    if step('kit_d'):
        # ファイアレッド改良パッチ（キット）の機能：L/R ボタン・あいての HP の数字
        import kit_d
        print('キットの機能（kit_d） %d' % kit_d.patch(r, enc, alloc_raw, tw))
    if step('kit_e'):
        # ファイアレッド改良パッチ（キット）の機能：マスターボール・伝説の再出現・わざマシン全部・チケット
        import kit_e
        print('キットの機能（kit_e） %d' % kit_e.patch(r, enc, alloc_raw, tw))
    if step('kit_f'):
        # ファイアレッド改良パッチ（キット）の機能：バトルタワー・マスタートレーナー
        import kit_f
        print('キットの機能（kit_f） %d' % kit_f.patch(r, enc, alloc_raw, tw))
    if step('eng_left'):
        # 英語のまま 残っていた 文（プログラムから だけ 呼ばれる スクリプト・基準＋ずれ で 指す 文・となりは 訳した 文）
        import eng_left
        print('英語の 残りの 直し %d' % eng_left.patch(r, enc, alloc_raw, tw))
    if step('ptr_audit_fix'):
        # 文でない所（データの頭として使うアドレス・音の波形・スクリプトの条件の表）への付けかえを英語版にもどす
        import ptr_audit_fix
        print('ポインタの点検の直し %d' % ptr_audit_fix.patch(r, enc, alloc_raw, tw))
    if step('v102_fixes'):
        # v1.0.2 の 直し（たたかいの なかで てもちを ひらくと ヒープが たりずに 止まる）。足す プログラムは v101_fixes の AT の まえ
        import v102_fixes
        assert r.code <= v102_fixes.AT, hex(r.code)
        print('v1.0.2 の 直し %d' % v102_fixes.apply(r.d))
    if step('v101_fixes'):
        # v1.0.1 の 直し（「LゅA」・L／R の あと 人が 止まったまま）。足す プログラムは あきの いちばん 後ろ（AT）
        import v101_fixes
        assert r.code <= v101_fixes.AT, hex(r.code)
        print('v1.0.1 の 直し %d' % v101_fixes.apply(r.d))
    if tw.freed:
        # あきにした所（まだ使っていない所）を指すものがないか（英語版の文の古いアドレスを書いてしまったもの）
        import reclaim
        from textwriter import SCRIPT_HI
        bad = reclaim.final_check(r, tw.free, [(DATA_BASE, DATA_END), (CODE_BASE, CODE_END)],
                                  [(0x2A8B00, SCRIPT_HI)])
        if bad:
            raise SystemExit('あきにした所（使わなくなった英語の文）を指している所がある（英語版の文のアドレスは '
                             'tw.done[元の場所] で いまの場所に かえる）: %s' % ', '.join('%07X→%07X' % x for x in bad[:20]))
    # あき領域の使った量（ほかの所が r.code を直接すすめることもあるので、最後にも確かめる）
    assert r.code <= CODE_END and tw.pos <= DATA_END, (hex(r.code), hex(tw.pos))
    print('あき領域: プログラム %X〜%X（%d / %d バイト）、データ %X〜%X（%d / %d バイト）' % (
        CODE_BASE, r.code, r.code - CODE_BASE, CODE_END - CODE_BASE, DATA_BASE, tw.pos, tw.pos - DATA_BASE, DATA_END - DATA_BASE))
    if tw.free.total:
        print('使わなくなった英語の文の所: %d / %d バイト使った（残り %d バイト、%d 区間、いちばん大きい %d バイト）' % (
            tw.free.total - tw.free.left(), tw.free.total, tw.free.left(), len(tw.free.iv), tw.free.largest()))
    left_skip = sorted(JP_SKIP - set(_STEPS))
    if left_skip:
        print('JP_SKIP の知らない名前: %s（使える名前: %s）' % (','.join(left_skip), ','.join(_STEPS)))
    if JP_SKIP & set(_STEPS):
        print('【JP_SKIP】とばした部分: %s（この ROM は 試し用。そのまま配らない）' % ','.join(x for x in _STEPS if x in JP_SKIP))
    open(OUT, 'wb').write(r.d)
    print('できた: %s  CRC32 %08X  プログラム %X まで' % (os.path.relpath(OUT, ROOT), zlib.crc32(r.d), r.code))

if __name__ == '__main__':
    main()
