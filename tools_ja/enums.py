# C の enum / #define から 数値→定数名 を作る（pokeemerald-expansion の include/constants 用）
import re


def load(path, prefix):
    txt = open(path, encoding='utf-8').read()
    txt = re.sub(r'//.*', '', txt)
    txt = re.sub(r'/\*.*?\*/', '', txt, flags=re.S)
    val, names = {}, {}
    for m in re.finditer(r'#define\s+(' + prefix + r'\w+)\s+(\(?[\w +\-()]+)', txt):
        val[m.group(1)] = m.group(2).strip()
    for body in re.findall(r'enum[^{]*\{(.*?)\}', txt, re.S):
        cur = -1
        for item in body.split(','):
            item = item.strip()
            if not item:
                continue
            if '=' in item:
                k, v = (x.strip() for x in item.split('=', 1))
                try:
                    cur = ev(v, val)
                except Exception:
                    continue
            else:
                k = item
                cur += 1
            val[k] = cur
    out = {}
    for k in val:
        if k.startswith(prefix):
            try:
                n = ev(val[k], val)
            except Exception:
                continue
            out.setdefault(n, k)
    return out


def ev(v, val, depth=0):
    if isinstance(v, int):
        return v
    if depth > 20:
        raise ValueError(v)
    expr = re.sub(r'[A-Za-z_]\w*', lambda m: str(ev(val[m.group(0)], val, depth + 1)) if m.group(0) in val else m.group(0), v)
    return int(eval(expr, {}, {}))
