# roms/journey.gba から日本語化した ROM（work/journey_jp.gba）を作る
#   python3 -I tools_ja/build.py
# あき領域の使い方（Journey v1.0.1 の使用領域は 0x1F7AAAC まで）
#   0x1F80000〜0x1F8FFFF：追加のプログラム
#   0x1F90000〜          ：日本語の文章などのデータ
import os, re, sys, struct, zlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from asm import assemble
from charmap import enc, dec
from textwriter import TextWriter

ROOT = os.path.join(HERE, '..')
SRC = os.path.join(ROOT, 'roms', 'journey.gba')
OUT = os.path.join(ROOT, 'work', 'journey_jp.gba')

CODE_BASE = 0x1F80000
DATA_BASE = 0x1F90000
DATA_END = 0x2000000


class Rom:
    def __init__(self, data):
        self.d = bytearray(data)
        self.src = bytes(data)
        self.code = CODE_BASE

    def put(self, off, b, expect=None):
        if expect is not None and bytes(self.d[off:off + len(expect)]) != expect:
            raise SystemExit('ちがう中身 %07X: %s（予定 %s）' % (off, self.d[off:off + len(expect)].hex(), expect.hex()))
        self.d[off:off + len(b)] = b

    def add_code(self, src):
        """あき領域にプログラムを置いて、その ROM オフセットを返す"""
        off = self.code
        b = assemble(src, off)
        self.put(off, b)
        self.code = (off + len(b) + 3) & ~3
        return off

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
    # RenderText（0x2B010C）の入口で TextPrinter の japanese（0x23 バイト目の bit5）を立てる
    r.hook(0x2B010C, bytes.fromhex('f0b5 4546 de46 5746'.replace(' ', '')), '''
        push {r4, r5, r6, r7, lr}
        mov r5, r8
        mov lr, r11
        mov r7, r10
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
    #   文字の幅の表（0xF81C2C、字体の番号と関数）の関数を、同じ決まりで isJapanese を決める関数に置きかえる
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
    table = {}
    for i in range(16):
        fid, fn = struct.unpack_from('<II', r.d, 0xF81C2C + 8 * i)
        table[fid] = fn - 0x08000001
    wrap = {}
    for i in range(16):
        fid, fn = struct.unpack_from('<II', r.d, 0xF81C2C + 8 * i)
        # 14・15・16 は描くときに FONT_SMALL・FONT_NORMAL にするので、幅もそれに合わせる
        f = table[{14: 0, 15: 0, 16: 1}.get(fid, fid)]
        if not (0x2B0D00 <= f < 0x2B0F00):
            continue
        if f not in wrap:
            wrap[f] = width_wrapper(f)
        r.put(0xF81C2C + 8 * i + 4, struct.pack('<I', 0x08000001 + wrap[f]))
    # GetStringWidth の isJapanese を 1 に（movs r3,#0 → movs r3,#1）
    r.put(0x2B255C, b'\x01\x23', b'\x00\x23')
    # expansion の「幅 0 の空白」CHAR_ZWS（0x3A）は日本語では「げ」。RenderText で読みとばしていたので
    # （do { … } while (currChar == CHAR_ZWS)）、その beq を消す。自動の折り返しの区切りにもしない
    r.put(0x2B01A0, b'\xc0\x46', b'\xf8\xd0')
    for a in (0x1C831E, 0x1C8380, 0x1C83EE):
        r.put(a, b'\x00', b'\x3a')
    # 道具の説明を拾ったときの窓（StripLineBreaks がその場に入っている）：「ー」のあとの改行を
    # CHAR_ZWS（＝げ）にするので、空白にする（adds r6,#0x3a → adds r6,#0）
    r.put(0x1F8D30, b'\x00\x36', b'\x3a\x36')
    # ずかんの まだ つかまえていない ポケモンの たかさ・おもさ（「??’??”」「????.? Lbs.」→「??? m」「???? kg」）
    # 「.」は あとが「?」だと「。」になるので点なし
    r.put(0xFED244, bytes.fromhex('fc130cacacac00e1ff'), bytes.fromhex('fc130cacacb4acacb2ff'[:18]))
    r.put(0xFED258, bytes.fromhex('acacacac00dfdbffffffff'), bytes.fromhex('acacacacadac00c6d6e7ad'))
    # 数字の 3 けたごとの「,」（お金など）。日本語版のように付けない（bne → b）
    r.put(0x2EBC5E, b'\xef\xe7', b'\xef\xd1')
    # 戦闘の文の {名前} などを入れるとき、空白を NBSP（0x39）にする。日本語の 0x39 は字なので空白のままにする
    #（負けたときのせりふ・「しゅるい なまえ」の区切りなど）
    r.put(0x301020, b'\x00\x33', b'\x39\x33')
    # Journey が足した大きい英語フォント 14・15（体力ゲージの名前など）は日本語の字がないので、
    # 描くときは FONT_SMALL（0）の日本語の字で描く（FontFunc の「movs r2,#14/15」→「movs r2,#0」）
    r.put(0x2B0D14 + 12, b'\x00\x22', b'\x0e\x22')
    r.put(0x2B0D38 + 12, b'\x00\x22', b'\x0f\x22')
    # 16x16 の英語フォント 16（戦闘のコマンドなど）は FONT_NORMAL（1）の日本語の字で描く
    r.put(0x2B0D5C + 12, b'\x01\x22', b'\x10\x22')
    # 右寄せの空白 CHAR_SPACER（0x77）は日本語の字では「ラ」になるので 0x00（空白）にする
    # （HeartSoul-JP の characters.h と同じ。数字の右寄せ・お金・StringFill などで文字として書くところだけ）
    # 手持ちの画面の「Lv5」：0x34（日本語では「ゃ」）を書いている所を F9 05（日本語フォントの Lv）にする
    r.hook(0x7D19C, bytes.fromhex('34232370434600225989'.replace(' ', ''))[:8], '''
        movs r3, #0xF9
        strb r3, [r4]
        movs r3, #5
        strb r3, [r4, #1]
        mov r3, r8
        movs r2, #0
        ldrh r1, [r3, #0xa]
        adds r0, r4, #2
        ldr r3, =0x0807D1A9
        bx r3
        .ltorg
    ''')
    # 手持ちの画面の「Lv5」（「{LV}」を strh 0xFF34 で書いて数字をつなげる所）も F9 05 に
    r.hook(0x28704C, bytes.fromhex('cc2310495b420b80'), '''
        ldr r1, =0x02003DB8
        movs r3, #0xF9
        strb r3, [r1]
        movs r3, #5
        strb r3, [r1, #1]
        adds r2, r1, #2
        ldrb r3, [r4]
        ldr r0, =0x08287059
        bx r0
        .ltorg
    ''')
    # ほかの「{LV}」を strh 0xFF34 で書く所
    r.hook(0x13EE08, bytes.fromhex('cc2342465b421380'), '''
        mov r2, r8
        movs r3, #0xF9
        strb r3, [r2]
        movs r3, #5
        strb r3, [r2, #1]
        movs r3, #0xFF
        strb r3, [r2, #2]
        ldr r3, =RET
        bx r3
        .ltorg
    ''')
    r.hook(0x2AD070, bytes.fromhex('cc23554c5b422380'), '''
        ldr r4, =LVBUF
        movs r3, #0xF9
        strb r3, [r4]
        movs r3, #5
        strb r3, [r4, #1]
        adds r6, #0x74
        movs r2, #0
        ldrb r1, [r6, #5]
        movs r3, #3
        adds r0, r4, #2
        push {r0}
        ldr r0, =0x082AD083
        mov r12, r0
        pop {r0}
        bx r12
        .ltorg
    '''.replace('LVBUF', '0x%X' % struct.unpack_from('<I', r.d, 0x2AD1C8)[0]))
    # バッグの手持ちの「Lv5」
    r.hook(0x27F9C8, bytes.fromhex('cc234a4668465b42'), '''
        mov r2, r9
        movs r3, #0xF9
        strb r3, [r2]
        movs r3, #5
        strb r3, [r2, #1]
        adds r0, r2, #2
        mov r1, r8
        movs r2, #0
        movs r3, #3
        push {r4}
        ldr r4, =0x0826DFBD
        mov r12, r4
        pop {r4}
        bl 8f
        ldr r3, =0x0827F9DF
        bx r3
    8:
        bx r12
        .ltorg
    ''')
    for a in (0x26E0C4, 0x2F754E, 0x2E6C46, 0x1CDFF6, 0x20CBE0, 0x20CBEE, 0x222C8A, 0xCC776, 0x2EB2A4, 0x2EB310):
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


SPECIES_0 = 0xABA760 - 0x2C - 0x108   # 種族の表（0x108 バイトおき）
NUM_SPECIES = 1575
ABILITY_0 = 0xB39320 - 0x1C            # 特性の表（0x1C バイトおき、名前 17 バイト）
NUM_ABILITIES = 320
STARTERS = 0xF67E88                     # スターター選びの名前の表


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
    # スターター選びの表（種族 2 バイト＋名前 16 バイト＋2 バイト、0x14 おき、34 件）
    for i in range(34):
        o = STARTERS + 0x14 * i
        sp = struct.unpack_from('<H', r.d, o)[0]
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
    return out


def strip_speaker(tr):
    """Journey は話し手の名前を名前の窓（0xEEB4B0 からの表：番号・文・名前）に出し、
    文の頭の「Name: 」を消して表示する。日本語では「ママ『」の形なので、表にある文は頭の名前を外す"""
    import struct
    d = open(SRC, 'rb').read()
    out = dict(tr)
    n = 0
    for o in range(0xEEB4B0, 0xEEFA4C, 12):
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
    for j in range(8, 0x340000 - 8, 2):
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
        if not (0x340000 <= p0 < len(d0)) or d0[p0] != c or not (0 <= p1 < len(d)) or d[p1] == c:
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
    for j in range(0, 0x340000 - 16, 2):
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
            if not (0x340000 <= p0 < len(d0)) or not (0 <= p1 < len(d)) or d0[p0] != c:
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
            if p % 4 or p >= 0x1000000:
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
    # パソコンのメニュー（0x0906A5xx の表から指されている）。後ろに FF を残すため room は英語＋1
    (0x106A588, 'Log off', 'おわる', 8),
    (0x106A590, 'Bill’s PC', 'マサキの パソコン', 10),
    (0x106A5AC, '{FD 01}’s PC', '{FD 01}のパソコン', 8),
    (0xFDA36C, 'Mailbox', 'メールボックス', 8),
    # タイプの名前（gTypesInfo の中にじかに入っている。ずかんのけんさくなど）
    (0xC45A68, 'Normal', 'ノーマル', 9),
    (0xC45A90, 'Fighting', 'かくとう', 9),
    (0xC45AB8, 'Flying', 'ひこう', 9),
    (0xC45AE0, 'Poison', 'どく', 9),
    (0xC45B08, 'Ground', 'じめん', 9),
    (0xC45B30, 'Rock', 'いわ', 9),
    (0xC45B58, 'Bug', 'むし', 9),
    (0xC45B80, 'Ghost', 'ゴースト', 9),
    (0xC45BA8, 'Steel', 'はがね', 9),
    (0xC45BD0, '???', '？？？', 9),
    (0xC45BF8, 'Fire', 'ほのお', 9),
    (0xC45C20, 'Water', 'みず', 9),
    (0xC45C48, 'Grass', 'くさ', 9),
    (0xC45C70, 'Electric', 'でんき', 9),
    (0xC45C98, 'Psychic', 'エスパー', 9),
    (0xC45CC0, 'Ice', 'こおり', 9),
    (0xC45CE8, 'Dragon', 'ドラゴン', 9),
    (0xC45D10, 'Dark', 'あく', 9),
    (0xC45D38, 'Fairy', 'フェアリー', 9),
    (0xC45D60, 'Stellar', 'ステラ', 9),
    # ポケトレ（DexNav）の画面
    (0xD159A0, 'Loot', 'もちもの'),
    (0xD159E8, 'Find it ', 'みつけて', 8),          # 後ろの「to scan」（0xD159F0）は別に指されていて、tr で「しらべる」
    (0xD159F8, 'its loot.', 'もちものを みよう'),
    (0xD15A04, 'It never drops', 'なにも もっていない'),
    (0xD15A14, 'items.', 'ようだ'),
    (0xD15A2C, 'No signal here.', 'ここでは つかえない'),
    (0xD15E20, 'Chain {FD 02}', 'れんさ {FD 02}'),
    (0xD15E2C, '{F8 00}Find {F8 03}Mark {F8 01}Exit', '{F8 00}さがす {F8 03}しるし {F8 01}やめる'),
    (0xCEF960, 'Trees', 'き'),
    # トレーナーの しゅるい（gTrainerClasses の中、13 バイト）
    (0xC3833C, 'Hiker', 'やまおとこ', 12),
    (0xC3834C, 'Team Aqua', 'アクアだん', 12),
    (0xC3836C, 'Cooltrainer', 'エリートトレーナー', 12),
    (0xC3837C, 'Bird keeper', 'とりつかい', 12),
    (0xC3838C, 'Collector', 'コレクター', 12),
    (0xC3839C, 'Swimmer♂', 'かいパンやろう', 12),
    (0xC383AC, 'Team Magma', 'マグマだん', 12),
    (0xC383BC, 'Expert', 'たつじん', 12),
    (0xC383CC, 'Aqua Admin', 'アクアだんかんぶ', 12),
    (0xC383DC, 'Black belt', 'からておう', 12),
    (0xC383EC, 'Aqua leader', 'アクアだんリーダー', 12),
    (0xC383FC, 'Hex maniac', 'オカルトマニア', 12),
    (0xC3840C, 'Aroma lady', 'アロマなおねえさん', 12),
    (0xC3841C, 'Ruin maniac', 'いせきマニア', 12),
    (0xC3842C, 'Interviewer', 'インタビュアー', 12),
    (0xC3843C, 'Tuber', 'うきわガール', 12),
    (0xC3844C, 'Tuber', 'うきわボーイ', 12),
    (0xC3845C, 'Lady', 'おじょうさま', 12),
    (0xC3846C, 'Beauty', 'おとなのおねえさん', 12),
    (0xC3847C, 'Rich Boy', 'おぼっちゃま', 12),
    (0xC3848C, 'Pokémaniac', 'マニア', 12),
    (0xC3849C, 'Guitarist', 'ギタリスト', 12),
    (0xC384AC, 'Kindler', 'ひのたまおやじ', 12),
    (0xC384BC, 'Camper', 'キャンプボーイ', 12),
    (0xC384CC, 'Picnicker', 'ピクニックガール', 12),
    (0xC384DC, 'Bug maniac', 'むしとりマニア', 12),
    (0xC384EC, 'Psychic', 'サイキッカー', 12),
    (0xC384FC, 'Gentleman', 'ジェントルマン', 12),
    (0xC3850C, 'Elite Four', 'してんのう', 12),
    (0xC3851C, 'Leader', 'ジムリーダー', 12),
    (0xC3852C, 'School kid', 'じゅくがえり', 12),
    (0xC3853C, 'Sr. And jr.', 'おやこ', 12),
    (0xC3854C, 'Winstrate', 'ウィンストレイト', 12),
    (0xC3855C, 'Pokéfan', 'だいすきクラブ', 12),
    (0xC3856C, 'Youngster', 'たんぱんこぞう', 12),
    (0xC3857C, 'Champion', 'チャンピオン', 12),
    (0xC3858C, 'Fisherman', 'つりびと', 12),
    (0xC3859C, 'Triathlete', 'トライアスリート', 12),
    (0xC385AC, 'Dragon tamer', 'ドラゴンつかい', 12),
    (0xC385BC, 'Ninja Boy', 'にんじゃごっこ', 12),
    (0xC385CC, 'Battle girl', 'バトルガール', 12),
    (0xC385DC, 'Parasol lady', 'パラソルおねえさん', 12),
    (0xC385EC, 'Swimmer♀', 'ビキニのおねえさん', 12),
    (0xC385FC, 'Twins', 'ふたごちゃん', 12),
    (0xC3860C, 'Sailor', 'ふなのり', 12),
    (0xC3861C, 'Cooltrainer', 'エリートトレーナー', 12),
    (0xC3862C, 'Magma Admin', 'マグマだんかんぶ', 12),
    (0xC3864C, 'Bug catcher', 'むしとりしょうねん', 12),
    (0xC3866C, 'Magma leader', 'マグマだんリーダー', 12),
    (0xC3867C, 'Lass', 'ミニスカート', 12),
    (0xC3868C, 'Young couple', 'ラブラブカップル', 12),
    (0xC3869C, 'Old couple', 'ろうふうふ', 12),
    (0xC386AC, 'Sis and bro', 'きょうだい', 12),
    (0xC386BC, 'Salon maiden', 'サロンメイデン', 12),
    (0xC386CC, 'Dome ace', 'ドームエース', 12),
    (0xC386DC, 'Palace maven', 'パレスガーディアン', 12),
    (0xC386EC, 'Arena tycoon', 'アリーナキャプテン', 12),
    (0xC386FC, 'Factory head', 'ファクトリーヘッド', 12),
    (0xC3870C, 'Pike queen', 'チューブクイーン', 12),
    (0xC3871C, 'Pyramid king', 'ピラミッドキング', 12),
    (0xC3873C, 'Youngster', 'たんぱんこぞう', 12),
    (0xC3874C, 'Bug catcher', 'むしとりしょうねん', 12),
    (0xC3875C, 'Lass', 'ミニスカート', 12),
    (0xC3876C, 'Sailor', 'ふなのり', 12),
    (0xC3877C, 'Camper', 'キャンプボーイ', 12),
    (0xC3878C, 'Picnicker', 'ピクニックガール', 12),
    (0xC3879C, 'Pokémaniac', 'マニア', 12),
    (0xC387AC, 'Super nerd', 'りかけいのおとこ', 12),
    (0xC387BC, 'Hiker', 'やまおとこ', 12),
    (0xC387CC, 'Biker', 'ぼうそうぞく', 12),
    (0xC387DC, 'Burglar', 'どろぼう', 12),
    (0xC387EC, 'Engineer', 'こうじいん', 12),
    (0xC387FC, 'Fisherman', 'つりびと', 12),
    (0xC3880C, 'Swimmer♂', 'かいパンやろう', 12),
    (0xC3881C, 'Cue ball', 'スキンヘッズ', 12),
    (0xC3882C, 'Gamer', 'ギャンブラー', 12),
    (0xC3883C, 'Beauty', 'おとなのおねえさん', 12),
    (0xC3884C, 'Swimmer♀', 'ビキニのおねえさん', 12),
    (0xC3885C, 'Psychic', 'サイキッカー', 12),
    (0xC3886C, 'Rocker', 'ロッカー', 12),
    (0xC3887C, 'Juggler', 'ジャグラー', 12),
    (0xC3888C, 'Tamer', 'もうじゅうつかい', 12),
    (0xC3889C, 'Bird keeper', 'とりつかい', 12),
    (0xC388AC, 'Black belt', 'からておう', 12),
    (0xC388BC, 'Rival', 'ライバル', 12),
    (0xC388CC, 'Scientist', 'けんきゅういん', 12),
    (0xC388DC, 'Boss', 'ボス', 12),
    (0xC388EC, 'Leader', 'ジムリーダー', 12),
    (0xC388FC, 'Team Rocket', 'ロケットだん', 12),
    (0xC3890C, 'Cooltrainer', 'エリートトレーナー', 12),
    (0xC3891C, 'Elite Four', 'してんのう', 12),
    (0xC3892C, 'Gentleman', 'ジェントルマン', 12),
    (0xC3893C, 'Rival', 'ライバル', 12),
    (0xC3894C, 'Champion', 'チャンピオン', 12),
    (0xC3895C, 'Channeler', 'きとうし', 12),
    (0xC3896C, 'Twins', 'ふたごちゃん', 12),
    (0xC3897C, 'Cool couple', 'いきなカップル', 12),
    (0xC3898C, 'Young couple', 'ラブラブカップル', 12),
    (0xC3899C, 'Crush kin', 'からてきょうだい', 12),
    (0xC389AC, 'Sis and bro', 'きょうだい', 12),
    (0xC389DC, 'Crush girl', 'バトルガール', 12),
    (0xC389EC, 'Tuber', 'うきわボーイ', 12),
    (0xC38A1C, 'Aroma lady', 'アロマなおねえさん', 12),
    (0xC38A2C, 'Ruin maniac', 'いせきマニア', 12),
    (0xC38A3C, 'Lady', 'おじょうさま', 12),
    (0xC38A4C, 'Painter', 'えかき', 12),
    # ずかんの まだ つかまえていない ポケモンの たかさ・おもさ（ヤード・ポンドの「??’??”」「????.? Lbs.」）。
    # 「.」は あとが「?」だと「。」になるので点なしで
    # 本だなの文（スクリプトからそろっていないポインタで指されている）
    (0x481A02, 'It’s filled with all sorts of books.', 'いろいろな ほんが ぎっしり つまっている'),
    # クラフト（材料から道具を作る）。0xCB1B1C の文から +0x54 で読まれていてポインタがない
    (0xCB1B70, 'You crafted {FD 02} {FD 03}!\\nPut away in the {FD 04} pocket.', '{FD 03}を {FD 02}こ つくった！\\n{FD 04}ポケットに しまった！'),
    (0xCB1B9E, '  There is not enough room in the Bag.\\nYour materials were kept.', '  バッグが いっぱいなので\\nざいりょうは そのまま のこした'),
    # トレーナーカード（.rodata の中。プログラムからじかに指されていない）
    (0x11392A8, 'TIME', 'じかん'),
    (0x11392D8, 'Time', 'じかん'),
    (0x1139308, 'TRAINER CARD', 'トレーナーカード'),
    (0x11393A0, 'RECORDS', 'きろく'),
    (0x11393AB, 'Back', 'もどる'),
    # お金の表示（ショップ・バッグなど、プログラム 5 か所から）。日本語は数字のあとに 円
    (0x106C12C, '¥{FD 02}', '{FD 02}円'),
    (0x105E7C0, 'Fly to where?', 'どこへ とぶ？'),   # そらをとぶ の地図（前のバイトが FF でなく、ポインタもない）
    (0xEF0354, 'Now on:', 'いまは'),   # デパートの エレベーター（関数の中の文で、取り出しから外れていた）
    (0xEF0F58, 'Now on:', 'いまは'),
    (0xC2C6AC, 'What will\\n{FD 23} do?', '{FD 23}は\\nどうする？'),   # サファリの たたかい
    (0xBE18AE, '  What will the\\nold man do?', 'おじいさんは\\nどうする？'),
    (0xF5A44C, 'League champion!\\nCongratulations!', 'リーグ チャンピオン！\\nおめでとう！'),   # でんどういり の画面
    (0xF5A46F, ' Welcome to Hall of Fame!', '  ようこそ でんどういりへ！'),   # 頭の字が まどの左で切れるので空白を足す
    (0xF5A48A, '  Pokémon Journey - v1.0', '   ポケモン ジャーニー v1.0'),
    (0xCDD7F8, '\\n\\n\\nAkira kinashi\\n\\n\\n', '\\n\\n\\nキナシ アキラ\\n\\n\\n'),   # スタッフロール
    (0xC2C65B, 'Yes\\nno', 'はい\\nいいえ'),   # しょうぶを やめるときの えらぶ所
    (0x10768A8, 'Ability', 'とくせい'),      # てもちの画面の見出し
    (0x1076AA0, 'Ability', 'とくせい'),
    (0x10819A8, 'Relearn', 'おぼえる'),      # 能力の画面の下の帯（5 字だと A ボタンの絵に重なる）（構造体の中にあり、ポインタで指されていない）
    (0x10819B0, 'Info', 'せつめい'),
    # ずかん（HGSS ふう）のステータスの所。.rodata の中にあり、ポインタで指されていない
    (0x11F94B8, 'Lvl', '{F9 05}'),
    (0x11F94C0, 'Spe', 'すば'),
    (0x11F94C4, 'Atk', 'こう'),
    (0x11F94C8, 'Sp.a', 'とこ'),
    (0x11F94D0, 'Def', 'ぼう'),
    (0x11F94D4, 'Sp.d', 'とぼ'),
    (0x11F94F8, 'Catch%: ', 'ほかく: '),
    (0x11F9504, 'Legendary', 'でんせつ'),
    (0x11F9510, 'Very hard', 'むずかしい'),
    (0x11F951C, 'Difficult', 'ややむずい'),
    (0x11F9528, 'Medium', 'ふつう'),
    (0x11F9538, 'Easy', 'かんたん'),
    (0x11F9540, 'Grow: ', 'そだち '),
    (0x11F9548, 'Med. Fast', 'ややはやい'),
    (0x11F9554, 'Erratic', 'ばらばら'),
    (0x11F955C, 'Fluctuating', 'へんどう'),
    (0x11F9568, 'Med. Slow', 'ややおそい'),
    (0x11F9574, 'Fast', 'はやい'),
    (0x11F957C, 'Slow', 'おそい'),
    (0x11F9584, 'EXP yield: ', 'けいけんち: '),
    (0x11F9590, 'Friendship:', 'なつきど:'),
    (0x11F95AC, 'Hatch steps:', 'ふか ほすう:'),
    (0x11F962C, 'Water {F9 0B}', 'すいちゅう{F9 0B}'),
    (0x11F96D8, '{F8 00}Toggle   {F8 0A}Moves', '{F8 00}きりかえ   {F8 0A}わざ'),
    (0xFED524, 'Area unknown', 'ぶんぷ ふめい'),
    (0xFE924C, '----------', 'ーーーーーー'),          # ずかんの一覧のまだ見ていない所
    (0xFED378, 'Size compared to ', 'おおきさくらべ: '),
    (0xFED4DC, 'Cry of', 'なきごえ'),
    (0xFED428, 'Search for Pokémon based on\\nselected parameters.', 'じょうけんを えらんで\\nポケモンを さがします'),
    (0xFED1D4, 'Searching…\\nPlease wait.', 'さがしています…\\nおまちください'),
    (0xFED50C, '{F8 0A} Day', '{F8 0A} ひる'),
    (0xF8209C, 'Player', 'しゅじんこう'),
    (0xF820A8, 'Pokédex', 'ずかん'),
    (0xF820B0, 'Time', 'じかん'),
    (0xF820B8, 'Badges', 'バッジ'),
    (0xF820C0, 'New Game', 'さいしょから'),
    (0xF820D0, 'Options', 'せってい'),
    (0xF82130, 'Continue', 'つづきから'),
    (0xF82148, 'Mystery gift', 'ふしぎなおくりもの'),
    (0xF82158, 'Mystery gift', 'ふしぎなおくりもの'),
    (0xF82168, 'Mystery events', 'ふしぎなできごと'),
    (0xFBDB74, 'Rival’s name?', 'ライバルの なまえは？'),
    # はい／いいえの選択肢（4 バイトずつの枠。「No」のあとの 00 はすき間なので使える）
    (0xC48688, 'Yes', 'はい'),
    (0xC4868C, 'No', 'いいえ', 3),
    (0xC486A8, 'Yes', 'はい'),
    (0xC486B0, 'No', 'いいえ', 3),
    (0xF8567C, 'Yes\\nNo', 'はい\\nいいえ'),     # はい／いいえの窓（gText_YesNo）
    # 最初の町を選ぶ一覧（名前 16 バイト＋4 バイト）
    (0xFBE970, 'Pallet Town', 'マサラタウン'),
    (0xFBE984, 'Viridian City', 'トキワシティ'),
    (0xFBE998, 'Pewter City', 'ニビシティ'),
    (0xFBE9AC, 'Cerulean City', 'ハナダシティ'),
    (0xFBE9C0, 'Amber Town', 'アンバータウン'),
    (0xFBE9D4, 'Vermilion City', 'クチバシティ'),
    (0xFBE9E8, 'Lavender Town', 'シオンタウン'),
    (0xFBE9FC, 'Celadon City', 'タマムシシティ'),
    (0xFBEA10, 'Fuchsia City', 'セキチクシティ'),
    (0xFBEA24, 'Saffron City', 'ヤマブキシティ'),
    (0xFBEA38, 'Cinnabar Island', 'グレンじま'),
]


def alloc_raw(tw, b):
    """FF をつけずにデータを置く（4 バイトそろえ）"""
    tw.pos = (tw.pos + 3) & ~3
    o = tw.pos
    tw.r.put(o, b)
    tw.pos += len(b)
    return o


ITEMS_0 = 0xAAE980      # gItemsInfo（0x30 バイトおき、名前 +0、複数形の名前 +4）


def patch_item_plural(r):
    """複数形の名前がない道具は英語の「s」を足す処理になるので、複数形の欄に名前を入れる"""
    n = 0
    for i in range(1006):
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
    (0xCA09B4, 'Brendan', 'ユウキ'),   # しんじんトレーナーの えらぶ画面
    (0xCB8CE0, 'Brendan', 'ユウキ'),
    (0x104F21C, 'Brendan', 'ユウキ'),
    (0xCA09E4, 'May', 'ハルカ'),
    (0xCB8CEC, 'May', 'ハルカ'),
    (0x104F20C, 'May', 'ハルカ'),
    (0x2719BC, 'Box', 'ボックス'),     # はじめの ボックスの名前（ボックス1 など）
    # わざの名前で英語のまま残っていたもの（ほかの文と同じ英語なので辞書の置きかえから外れていた）
    (0xB2085C, 'Bite', 'かみつく'),
    (0xB2129C, 'Thunderbolt', '10まんボルト'),
    (0xB2131C, 'Thunder', 'かみなり'),
    (0xB2151C, 'Hypnosis', 'さいみんじゅつ'),
    (0xB2155C, 'Meditate', 'ヨガのポーズ'),
    (0xB2171C, 'Screech', 'いやなおと'),
    (0xB21ADC, 'Metronome', 'ゆびをふる'),
    (0xB21C5C, 'Sludge', 'ヘドロこうげき'),
    (0xB22D1C, 'Spikes', 'まきびし'),
    (0xB2319C, 'Spark', 'スパーク'),
    (0xB2385C, 'Moonlight', 'つきのひかり'),
    (0xB23D5C, 'Swallow', 'のみこむ'),
    (0xB2425C, 'Superpower', 'ばかぢから'),
    (0xB2455C, 'Grudge', 'おんねん'),
    (0xB2525C, 'Bounce', 'とびはねる'),
    (0xB2CE9C, 'Thunderclap', 'じんらい'),
    (0x107C55C, 'Store', 'あずける'),   # そだてやの メニュー（かんたん会話の「おみせ」がついていた）
    (0x107EA80, 'Store', 'あずける'),
    (0x119BA74, 'Sun', 'にち'),   # メニューの とけいの曜日（名前の置きかえで「たいよう」になっていた）
    (0x1069158, 'Fresh water{FC 13 48}¥200', 'おいしいみず{FC 13 48}200円'),   # じどうはんばいき
    (0x1069160, 'Soda pop{FC 13 48}¥300', 'サイコソーダ{FC 13 48}300円'),
    (0x1069168, 'Lemonade{FC 13 48}¥350', 'ミックスオレ{FC 13 48}350円'),
    (0x10686B0, 'Fresh water{FC 13 57}{FC 06 00}¥200', 'おいしいみず{FC 13 57}{FC 06 00}200円'),
    (0x10686B8, 'Soda pop{FC 13 57}{FC 06 00}¥300', 'サイコソーダ{FC 13 57}{FC 06 00}300円'),
    (0x10686C0, 'Lemonade{FC 13 57}{FC 06 00}¥350', 'ミックスオレ{FC 13 57}{FC 06 00}350円'),
    (0xAAF610, 'Iron', 'ブロムヘキシン'),   # 道具の名前（前が FF でないので取り出しから外れていた）
    (0xEF0A6C, 'Forestbadge', 'フォレストバッジ'),   # バッジの名前（Journey で足されたもの）
    (0x106BC24, 'Forestbadge', 'フォレストバッジ'),
    (0x11A9580, 'Buy', 'かう'),          # ショップのメニュー
    (0x11A959C, 'Buy', 'かう'),
    (0x11A9588, 'Sell', 'うる'),
    (0x1ADDD0, 'Unknown', 'ふめい'),
    (0xF85888, 'Speed', 'すばやさ'),
    (0x1076864, 'Camomons Battle', 'カモモンズバトル'),
    (0x107EAB0, 'Give', 'あげる'),
    (0x107EAB4, 'Give', 'あげる'),
    (0x11AB380, 'Friend', 'ともだち'),
]


def patch_shop_money(r, alloc_raw, tw):
    """ショップの左上の「MONEY」（32x8 のスプライト、0x10790F8）を「おかね」に"""
    import sprite_text as S

    def edit(buf):
        px = S.get(buf, 0, 4, 1)
        for row in px:
            row[:] = [0] * len(row)
        S.text(px, r.d, list(enc('おかね')), 2, 31, 0, 7, -3, 5, None, adv=9)  # かげをつけると字がつぶれる
        S.put(buf, 0, 4, 1, px)
    return S.replace(r, alloc_raw, tw, 0x10790F8, 128, edit)


def patch_ptr_auto(r, tw, tr):
    """4 バイトそろえのポインタ（表・プログラムの定数）が指す英語の文で、訳があるのにまだ英語のもの → 日本語へ付けかえる"""
    import numpy as np
    d0 = open(SRC, 'rb').read()
    a = np.frombuffer(d0[:len(d0) // 4 * 4], dtype=np.uint32)
    idx = np.nonzero((a > 0x08340000) & (a < 0x0A000000))[0]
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
    Journey の表 0xC41940（300 件）は tr/trainer_names.txt、FR の表 0xB6556C（674 件）は tr/trainer_names_fr.txt"""
    n = 0
    for fn, base, cnt, stride, room in (('trainer_names.txt', 0xC41940, 300, 52, 11), ('trainer_names_fr.txt', 0xB6556C, 674, 52, 11),
                                        ('decor_names.txt', 0xA880AD, 121, 0x28, 16)):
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
        v = struct.unpack_from('<I', r.d, slot)[0] - 0x08000000
        v0 = struct.unpack_from('<I', r.src, slot)[0] - 0x08000000 if hasattr(r, 'src') else v
        if bytes(r.d[v:v + len(enc(en)) + 1]) != enc(en) + b'\xff' and \
                (not hasattr(r, 'src') or bytes(r.src[v0:v0 + len(enc(en)) + 1]) != enc(en) + b'\xff'):
            print('PTR_TEXT ちがう', hex(slot), en)
            continue
        r.put(slot, struct.pack('<I', 0x08000000 + tw.alloc(enc(jp))))


def patch_inplace(r):
    for off, en, jp, *room in INPLACE:
        e = enc(en)
        j = enc(jp)
        size = room[0] if room else len(e)
        assert len(j) <= size, jp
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
        slot = 0xAAE978 + 0x30 * int(iid)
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
        r.put(0xB1FD60 + 0x40 * int(mid), struct.pack('<I', 0x08000000 + tw.alloc(enc(jp))))
        n += 1
    return n


# お金のまど（Journey の PrintMoneyAmount 0x2EB240：自動はんばいき・ショップ・PC など共通）
# 英語版は「(8-けた数) 個の空白(0x00) + ¥ + 数字」を x=26 から書いて右寄せにしている
# （英語の小さい字は 空白も ¥ も数字も 幅 6 なので、右はしが 26+54=80 にそろう）。
# 日本語では 空白（0x00）が日本語の字の幅 8、「円」も日本語の字なので、
# 空白 4 個で 8 ドットずれて、最後の数字がまどの右はし（80）で切れ、「円」は外に出る。
# → 空白でうめるのをやめ、x = (もとの x + 54) − GetStringWidth(1, 文字列, 0) で右寄せにする。
#   （このまどの字体は 1（FONT_NORMAL の幅表：数字 6・円 8）。9 けた以上の道も 0x2F7C0C に字体 1・幅 54 を渡している）
#   8 けた（空白 0 個）の場合も同じ道を通す（beq を消す）。9 けた以上の道（0x2F7C0C で切りつめ）はそのまま。
def patch_money_box(r):
    # cmp r3,#2 ; beq（8 けたは空白なしの別の道）→ nop
    r.put(0x2EB30C, b'\xc0\x46', b'\x1f\xd0')
    # 0x2EB310（movs r1,#0 ; movs r0,r7 ; adds r2,r4,#1 ; bl memset の前半）→ あき領域へ
    # 0x2EB30E の ldr r7,=gStringVar4 は そのまま。終わったら 0x2EB2CA（AddTextPrinter の組み立て）へもどる
    r.hook(0x2EB310, bytes.fromhex('00213800621c16f5'), '''
        movs r0, r7
        ldr r1, =0x0906C12C
        ldr r3, =0x0826E129
        bl 9f
        movs r0, #1
        movs r1, r7
        movs r2, #0
        ldr r3, =0x082B24E1
        bl 9f
        adds r5, #54
        subs r5, r5, r0
        lsls r5, r5, #24
        lsrs r5, r5, #24
        ldr r3, =0x082EB2CB
        bx r3
    9:
        bx r3
        .ltorg
    ''')


def patch_easychat(r, tw):
    """かんたん会話の決まった文（バトルフロンティア・テント・トレーナータワーなどのトレーナーのせりふ）。
    英語の単語を並べただけでは日本語にならないので、6 語の並び（tr/easychat.tsv）が同じなら、
    ConvertEasyChatWordsToString（0x81568E4）で日本語の文をそのまま写す。"""
    for w, jp in EC_WORDS.items():
        g, i = w >> 9, w & 511
        wd = struct.unpack_from('<I', r.d, 0xD20AF8 + 12 * g + 4)[0] - 0x08000000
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
    # 入口（0x1568E4）の r0〜r3 は引数なので r3 を使う r.hook は使えない。r4 で飛ぶ形を 12 バイトで書く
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
        ldr r4, =0x081568F1
        bx r4
        .ltorg
    '''.replace('TABLE_END', '0x%X' % (0x08000000 + toff + len(tbl))).replace('TABLE', '0x%X' % (0x08000000 + toff)))
    r.put(0x1568E4, assemble('push {r4, r5, r6, r7, lr}\nldr r4, [pc, #4]\nbx r4\nnop\n.word 0x%X' % (0x08000000 + stub + 1), 0x1568E4),
          bytes.fromhex('f0b5de4657464e464546e0b5'))
    return len(rows)


def main():
    r = Rom(open(SRC, 'rb').read())
    if zlib.crc32(r.d) != 0xE64F66A8:
        raise SystemExit('roms/journey.gba が Journey v1.0.1 ではない')
    patch_japanese_font(r)
    tw = TextWriter(r, DATA_BASE, DATA_END)
    missing = []
    n = patch_names(r, tw, *load_names(), missing)
    tr_all = strip_speaker(load_tr())
    n2 = patch_text(tw, tr_all)
    # 「Lv」の字（0x34）は日本語の字では「ゃ」。文の頭の 0x34 は F9 05（日本語フォントの Lv）にする
    nlv = 0
    for t in list(tw.starts):
        e = r.d.find(b'\xff', t, t + 200)
        if e > t and r.d[t] == 0x34 and (e == t + 1 or r.d[t + 1] in (0xFD, 0xFC, 0xF9, 0xB0) or 0xA1 <= r.d[t + 1] <= 0xAA):
            tw.replace(t, b'\xf9\x05' + bytes(r.d[t + 1:e]))
            nlv += 1
    print('Lv の字 %d か所' % nlv)
    patch_inplace(r)
    print('トレーナーの名前 %d 人' % patch_trainer_names(r))
    patch_ptr_text(r, tw)
    print('表から指される文（自動）%d か所' % patch_ptr_auto(r, tw, tr_all))
    patch_item_plural(r)
    print('かんたん会話の文 %d' % patch_easychat(r, tw))
    print('道具の説明（2 行） %d' % patch_desc2(r, tw))
    print('わざの説明（2 行） %d' % patch_move_desc2(r, tw))
    patch_money_box(r)
    # たたかいの {FD 3B}（Your / your / The opposing）：1 字目を英語の大文字・小文字（Y・y・T）でさしかえている。
    # 日本語の「あなた」「あいて」の 1 字目「あ」にする
    for a, en in ((0x301894, 0xD3), (0x3018AA, 0xED), (0x3018C0, 0xCE), (0x301948, 0xE8), (0x3013DA, 0xC9)):
        r.put(a, bytes([0x01, 0x23]), bytes([en, 0x23]))
    # 0x11AB468「Your」はほかの「Your」の訳（おまえの）でうまっているので、ここだけ「あなた」に
    r.put(0x11AB468, enc('あなた') + b'\xff' * 2)
    # たたかいの とくせいの帯：「名前’s」をプログラムで付けている。’ を「の」にし、s を足さない
    r.put(0x115408, b'\x19\x20', b'\xb4\x20')
    r.put(0x11540E, b'\x02\xe0', b'\xcd\x29')
    import naming_kb, naming_labels
    naming_labels.patch(r)
    naming_kb.patch(r, lambda b: tw.alloc(b[:-1]) if b.endswith(b'\xff') else alloc_raw(tw, b))
    nf, left = patch_inline_first_char(r, tw)
    import summary_labels
    import type_icons
    print('タイプの絵 （指している所 %d）' % type_icons.patch(r, enc, alloc_raw, tw))
    import dex_gfx, dex_tabs
    print('ずかんの見出し （指している所 %d、足した字の絵 %d）' % dex_tabs.patch(r, enc, alloc_raw, tw))
    print('ずかんの一覧の下 （指している所 %d、足した字の絵 %d）' % dex_gfx.patch_bg(r, enc, alloc_raw, tw))
    print('ずかんのけんさく （指している所 %d、足した字の絵 %d）' % dex_gfx.patch_search(r, enc, alloc_raw, tw))
    print('ずかんの絵 （指している所 %d）' % dex_gfx.patch(r, enc, alloc_raw, tw))
    import party_ability_gfx, more_gfx
    print('たたかい・ボックス・おかねのまど の絵の英語 （指している所 %d）' % more_gfx.patch(r, enc, alloc_raw, tw))
    import bag_gfx
    print('バッグの SEL INFO・てもちの画面の長いわざの名前・小さいョ （%d）' % bag_gfx.patch(r, enc, alloc_raw, tw))
    print('たたかいの てもちの画面の Ability （指している所 %d）' % party_ability_gfx.patch(r, enc, alloc_raw, tw))
    print('ショップの MONEY （指している所 %d）' % patch_shop_money(r, alloc_raw, tw))
    print('能力の画面の見出し 字の絵 %d 枚（飛び先 %X、呼び出し %d か所）' % summary_labels.patch(r, tw, enc, alloc_raw))
    print('文のつなげ（1文字目が命令）%d か所' % patch_inline_strcat(r))
    print('文のつなげ（空白のあと adds）%d か所' % patch_inline_strcat_adds(r))
    # ずかんの高さ・重さ：Journey は設定（セーブの +0x1586 が 0x4F31、+0x158A の 0x30 が 0）のときだけメートル法。
    # 日本版はメートル法なので、設定にかかわらずメートル法にする（比べる所を消し、文字の位置 0 から書く）
    for a in (0x20BCEA, 0x20BCF8):                         # 高さ：bne → nop
        r.put(a, b'\xc0\x46')
    r.put(0x20BCF4, b'\x00\x21', b'\x19\x40')          # ands r1,r3 → movs r1,#0
    r.put(0x20C9EC, b'\x00\xe0', b'\x00\xd0')          # 重さ：beq → b
    r.put(0x20C9FC, b'\x00\xe0', b'\x00\xd0')
    r.put(0x20C9F8, b'\x00\x21', b'\x19\x40')
    r.put(0x20CA16, b'\xff\x22', b'\x2e\x3a')          # 「kg.」の「.」をやめる（subs r2,#0x2E → movs r2,#0xFF）
    # ずかんの進化の「{LV}{UP_ARROW}」（日本語では「ゃル」）→ 日本語フォントの Lv
    r.put(0x513129, b'\xf9\x05', b'\x34\x79')
    # ずかんの分類「たね ポケモン」→「たねポケモン」（CopyMonCategoryText の空白の後の adds r1,#1 を消す）
    r.put(0x1ADD7E, b'\xc0\x46', b'\x01\x31')
    print('最初の1文字を命令に書きこんでいる所 %d か所（直せない %s）' % (nf, left[:10]))
    import json
    json.dump(missing, open(os.path.join(ROOT, 'work', 'missing.json'), 'w'), ensure_ascii=False, indent=0)
    print('名前・説明 %d 件（見つからない %d 件 → work/missing.json）、文章 %d 件、あき領域 %X まで' % (n, len(missing), n2, tw.pos))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    # 最後の安全網：スクリプトの命令のバイト（本物のポインタの引数でない所）が変わっていたら英語版にもどす
    import script_guard
    for o, jp, en in script_guard.restore(r.d, r.src, script_guard.bad_slots(r.src)):
        print('スクリプトを戻した %07X %02X→%02X' % (o, jp, en))
    # わざの画面の こうかの しるし（◎○△×）・トレーナーのポケモンの性格値を英語版と同じに
    import battle_fixes
    print('たたかいの直し %s' % (battle_fixes.patch(r, enc, alloc_raw, tw),))
    import dex_fixes
    print('ずかん・トロフィー・M-INFO などの表示の直し %d' % dex_fixes.patch(r, enc, alloc_raw, tw))
    import summary_fixes
    print('能力の画面・ボックス・トレーナーカード・でんどういり の直し %d' % summary_fixes.patch(r, enc, alloc_raw, tw))
    import form_fixes
    print('ずかんの すがた・コンテストわざの見出しの直し %d' % form_fixes.patch(r, enc, alloc_raw, tw))
    import summary_fixes2
    print('能力の画面の Exp.・Sheen・コンテストの部門・コンテストわざの説明の直し %d' % summary_fixes2.patch(r, enc, alloc_raw, tw))
    import summary_fixes3
    print('能力の画面の わざの PP・下の帯の直し %d' % summary_fixes3.patch(r, enc, alloc_raw, tw))
    import dexnav_fixes, misc_fixes
    print('ポケトレ・たたかいの じょうほうの画面の直し %d' % dexnav_fixes.patch(r, enc, alloc_raw, tw))
    print('クラフト・わざを おもいださせる画面・ずかんの種族値・ボックスの小さいまど の直し %d' % misc_fixes.patch(r, enc, alloc_raw, tw))
    import final_fixes
    print('ボックスの名前・たたかいの じょうほうの画面の「+」の直し %d' % final_fixes.patch(r, enc, alloc_raw, tw))
    import bag_info_fixes
    print('バッグの SELECT の じょうほう（きのみ・わざマシン）と「?????」の ポインタの直し %d' % bag_info_fixes.patch(r, enc, alloc_raw, tw))
    # 文でない所（データの頭として使うアドレス・音の波形・スクリプトの条件の表）への付けかえを英語版にもどす
    import ptr_audit_fix
    print('ポインタの点検の直し %d' % ptr_audit_fix.patch(r, enc, alloc_raw, tw))
    open(OUT, 'wb').write(r.d)
    print('できた: work/journey_jp.gba  CRC32 %08X  プログラム %X まで' % (zlib.crc32(r.d), r.code))


if __name__ == '__main__':
    main()
