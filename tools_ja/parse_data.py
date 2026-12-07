# pokeemerald-expansion の data の .h から、定数ごとの名前・説明の文字列を取り出す
#   parse(パスのリスト) → {定数: {欄: 文字列}}
import re

STR = r'"((?:[^"\\]|\\.)*)"'
FIELD = re.compile(r'\.(\w+)\s*=\s*(?:_\(|COMPOUND_STRING\(|ITEM_NAME\(|ITEM_PLURAL_NAME\()?\s*((?:' + STR + r'\s*)+)\)?|\.(\w+)\s*=\s*(s\w+)\s*,')
ENTRY = re.compile(r'^\s*\[(\w+)\]\s*=', re.M)
STATIC = re.compile(r'static const u8 (s\w+)\[\]\s*=\s*(?:_\(|COMPOUND_STRING\()\s*((?:' + STR + r'\s*)+)\)', re.S)


def join(lits):
    return ''.join(re.findall(STR, lits))


def parse(paths, fields=('speciesName', 'categoryName', 'description', 'name', 'pluralName')):
    text = ''
    for p in paths:
        text += open(p, encoding='utf-8').read() + '\n'
    statics = {m.group(1): join(m.group(2)) for m in STATIC.finditer(text)}
    out = {}
    ms = list(ENTRY.finditer(text))
    for i, m in enumerate(ms):
        body = text[m.end(): ms[i + 1].start() if i + 1 < len(ms) else len(text)]
        e = out.setdefault(m.group(1), {})
        for f in FIELD.finditer(body):
            if f.group(1) in fields and f.group(1) not in e:
                e[f.group(1)] = join(f.group(2))
            elif f.group(4) in fields and f.group(5) in statics and f.group(4) not in e:
                e[f.group(4)] = statics[f.group(5)]
    return out
