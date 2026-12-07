# ポケモン第3世代の文字コード（charmap.txt は HeartSoul-JP のもの）
#   enc('こんにちは{PLAYER}\\n…') → bytes（最後の FF はつけない）
#   dec(bytes) → 文字列（英語の文字を優先。制御コードは {FC 01 02} のように書く）
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ENC, DEC, MACRO = {}, {}, {}
for line in open(os.path.join(HERE, 'charmap.txt'), encoding='utf-8'):
    line = line.split('@')[0].strip()
    m = re.match(r"^'(.+)'\s*=\s*([0-9A-Fa-f]{2})$", line)
    if m:
        c = m.group(1).replace("\\'", "'")
        b = int(m.group(2), 16)
        ENC.setdefault(c, b)
        DEC.setdefault(b, c)
        continue
    m = re.match(r'^([A-Z_0-9]+)\s*=\s*((?:[0-9A-Fa-f]{2}\s*)+)$', line)
    if m:
        MACRO.setdefault(m.group(1), bytes(int(x, 16) for x in m.group(2).split()))

DECJ_REF = [None]

# FC の後ろにつく引数の数（pokeemerald の sExtCtrlCodeLengths - 1）
FC_ARGS = [0, 1, 1, 1, 3, 1, 1, 0, 1, 0, 0, 2, 1, 1, 1, 0, 2, 1, 1, 1, 1, 0, 0, 0, 0]
DEC[0x00] = ' '
for b, s in ((0xFE, '\\n'), (0xFA, '\\l'), (0xFB, '\\p')):
    DEC[b] = s


def enc(s, jp=True):
    out = bytearray()
    i = 0
    while i < len(s):
        c = s[i]
        if c == '{':
            j = s.index('}', i)
            name = s[i + 1:j]
            if name in MACRO:
                out += MACRO[name]
            else:
                out += bytes(int(x, 16) for x in name.split())
            i = j + 1
            continue
        if c == '\\':
            out.append({'n': 0xFE, 'l': 0xFA, 'p': 0xFB}[s[i + 1]])
            i += 2
            continue
        if c == ' ':
            out.append(0x00)
        elif c in ENC:
            out.append(ENC[c])
        else:
            raise ValueError('使えない文字: %r（%s）' % (c, s))
        i += 1
    return bytes(out)


def dec(b):
    out = []
    i = 0
    while i < len(b):
        x = b[i]
        if x == 0xFF:
            break
        if x == 0xFC and i + 1 < len(b):
            n = FC_ARGS[b[i + 1]] if b[i + 1] < len(FC_ARGS) else 0
            out.append('{%s}' % ' '.join('%02X' % y for y in b[i:i + 2 + n]))
            i += 2 + n
            continue
        if x == 0x53 and i + 1 < len(b) and b[i + 1] == 0x54 and DEC is not DECJ_REF[0]:
            out.append('{PKMN}')           # ポケモンの記号（英語版）
            i += 2
            continue
        if x in (0xFD, 0xF9, 0xF8) and i + 1 < len(b):
            out.append('{%02X %02X}' % (x, b[i + 1]))
            i += 2
            continue
        if x in DEC and x not in (0xF7,):
            out.append(DEC[x])
        else:
            out.append('{%02X}' % x)
        i += 1
    return ''.join(out)


# 日本語版の ROM を読むとき用（かな・日本語の記号を優先）
DECJ = dict(DEC)
DECJ_REF[0] = DECJ
_JP_SET = set()
for _line in open(os.path.join(HERE, 'charmap.txt'), encoding='utf-8'):
    _line = _line.split('@')[0].strip()
    _m = re.match(r"^'(.+)'\s*=\s*([0-9A-Fa-f]{2})$", _line)
    if _m and (ord(_m.group(1)[0]) >= 0x3000 or _m.group(1) in '「」『』・'):
        _b = int(_m.group(2), 16)
        if _b not in _JP_SET:
            DECJ[_b] = _m.group(1)
            _JP_SET.add(_b)
DECJ[0x00] = ' '
DECJ[0xB0] = '…'


def decj(b):
    global DEC
    save = DEC
    DEC = DECJ
    try:
        return dec(b)
    finally:
        DEC = save
