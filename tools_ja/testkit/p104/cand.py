from common import *
def ci_find(s_bytes):
    # case-insensitive search for ASCII-ish letters: charmap uppercase BB-D4, lowercase D5-EE
    import re
    pat = b''
    for c in s_bytes:
        if 0xBB <= c <= 0xD4: pat += b'[' + re.escape(bytes([c])) + re.escape(bytes([c+0x1A])) + b']'
        elif 0xD5 <= c <= 0xEE: pat += b'[' + re.escape(bytes([c-0x1A])) + re.escape(bytes([c])) + b']'
        else: pat += re.escape(bytes([c]))
    return [m.start() for m in re.finditer(pat, NEW, re.S)]
def score(off, n, c, L):
    a = sum(1 for k in range(1, 33) if OLD[off-k] == NEW[c-k])
    b = sum(1 for k in range(0, 32) if OLD[off+L+k] == NEW[c+L+k])
    return a + b
def best(off, en, extra_ff=True):
    e = enc(en)
    L = len(e)
    cs = ci_find(e + (b'\xff' if extra_ff else b''))
    sc = sorted(((score(off, en, c, L), c) for c in cs), reverse=True)
    return sc
