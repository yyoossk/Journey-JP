"""tr/manual*.txt の訳を確かめる：python3 -I tools_ja/check_manual.py tr/manual_reach_0.txt
使えない文字・1 行 25 文字・制御コードの数"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from charmap import enc

W = {'{FD 01}': 7, '{FD 06}': 7, '{FD 02}': 8, '{FD 03}': 8, '{FD 04}': 8}


def width(seg):
    n = 0
    for m in re.finditer(r'\{[^}]*\}|.', seg):
        t = m.group()
        n += W.get(t, 0 if t.startswith('{') else 1)
    return n


bad = 0
for path in sys.argv[1:]:
    lines = [l for l in open(path, encoding='utf-8').read().split('\n') if not l.startswith('#')]
    for i, l in enumerate(lines):
        if not l.startswith('@@ '):
            continue
        en, ja = l[3:], lines[i + 1] if i + 1 < len(lines) else ''
        msg = []
        try:
            enc(ja.replace('+', '{F9 04}').replace('(', '{F9 13}').replace(')', '{F9 14}'))
        except Exception as e:
            msg.append(str(e))
        for seg in re.split(r'\\[npl]', ja):
            if width(seg) > 25:
                msg.append('長い行: ' + seg)
        # {F9 04} は日本語フォントの「+」（原文の「+」のかわり）なので数えない
        if sorted(x for x in re.findall(r'\{[^}]*\}', en) if x != '{F9 04}') != sorted(x for x in re.findall(r'\{[^}]*\}', ja) if x != '{F9 04}'):
            msg.append('制御コードがちがう')
        if msg:
            bad += 1
            print(en[:50], '→', ja[:50], msg)
print('問題', bad)
