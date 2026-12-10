# 訳のファイルを確かめる
#   python3 -I tools_ja/check_tr.py tr/ja/jo_001.txt …（なしなら tr/ja/*.txt 全部）
# 調べること：原文の @@ が全部あるか・使えない文字・1行 25 文字・制御コードが原文と同じか
import os, sys, re, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from charmap import enc

ROOT = os.path.join(HERE, '..')
MAXW = 25
NAMEW = {'FD 01': 7, 'FD 06': 7, 'FD 02': 8, 'FD 03': 8, 'FD 04': 8, 'FD 05': 0}


def read_tr(path):
    out, key = {}, None
    for line in open(path, encoding='utf-8'):
        line = line.rstrip('\n')
        if line.startswith('@@ '):
            key = line[3:].strip()
        elif key is not None and line.strip():
            out[key] = line
            key = None
    return out


def width(line):
    w = 0
    for tok in re.findall(r'\{[^}]*\}|.', line):
        if tok.startswith('{'):
            w += NAMEW.get(tok[1:6], 0) if tok.startswith('{FD') else 0
        else:
            w += 1
    return w


def codes(s):
    # {F9 04} は日本語フォントの「+」（「+」0x2E は日本語では「ん」になる）。原文の「+」のかわりに使う
    return sorted(x for x in re.findall(r'\{[^}]*\}', s) if x not in ('{PKMN}', '{F9 04}'))


def check(path):
    src = read_tr(os.path.join(ROOT, 'tr', 'src', os.path.basename(path)))
    ja = read_tr(path)
    errs = []
    for k in src:
        if k not in ja:
            errs.append('%s 訳がない' % k)
    for k, j in ja.items():
        if k not in src:
            errs.append('%s 原文にない場所' % k)
            continue
        if j.strip() == '-':
            continue
        try:
            enc(j)
        except Exception as e:
            errs.append('%s %s' % (k, e))
            continue
        if re.search(r'[一-内冇-鿿、。％〜（）＆]', j):
            errs.append('%s 使えない文字' % k)
        # 英語の複数形の s だけが入る {FD 01} は、日本語では使わない
        if codes(j) != codes(src[k]) and k not in ('04F6FEC', '0452404'):
            errs.append('%s 制御コードがちがう %s / 原文 %s' % (k, codes(j), codes(src[k])))
        if not re.search(r'\\[nlp]', src[k]):
            # 改行のない原文：メニューの項目・戦闘のメッセージなど
            if '{' not in src[k] and not re.search(r'[!?.…]', src[k]) and not re.search(r'\\[nlp]', j) and len(src[k]) <= 24 and width(j) > int(len(src[k]) * 0.75) + 1 and width(j) > 4:
                errs.append('%s 項目名が長い(%d、目安 %d まで): %s' % (k, width(j), int(len(src[k]) * 0.75) + 1, j))
            elif width(j) > 40:
                errs.append('%s 長すぎる(%d): %s' % (k, width(j), j))
            continue
        pages = re.split(r'\\p', j)
        for pg in pages:
            for ln in re.split(r'\\[nl]', pg):
                if width(ln) > MAXW:
                    errs.append('%s 長い行(%d): %s' % (k, width(ln), ln))
    return errs, len(ja), len(src)


if __name__ == '__main__':
    paths = sys.argv[1:] or sorted(glob.glob(os.path.join(ROOT, 'tr', 'ja', '*.txt')))
    bad = 0
    for p in paths:
        errs, n, m = check(p)
        print('%s：%d/%d 件、問題 %d' % (os.path.basename(p), n, m, len(errs)))
        for e in errs[:200]:
            print('  ', e)
        bad += len(errs)
    sys.exit(1 if bad else 0)
