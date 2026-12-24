from common import *
import collections, sys
CODE_OLD, CODE_NEW = 0x30B600, 0x2DD508
def ldr_lits(d, a0, a1):
    out = []
    for a in range(a0 & ~1, a1, 2):
        h = d[a] | d[a+1] << 8
        if h & 0xF800 == 0x4800:
            L = ((a + 4) & ~3) + (h & 0xFF) * 4
            if L + 4 <= len(d):
                out.append((a, L, struct.unpack_from('<I', d, L)[0]))
    return out
def strof(d, v):
    t = v - 0x08000000
    if 0x100000 <= t < len(d):
        e = d.find(b'\xff', t, t + 120)
        if e > t: return d[t:e+1]
    return None
_idx = {}
def code_refs_to_content(d, content, code_end):
    """code literal slots (< code_end) whose value points to a string with this content"""
    res = []
    for h in findall(d, content):
        for p in ptrs_to(d, h):
            if p < code_end: res.append((p, h))
    return res
def ldr_sites(d, L):
    r=[]
    for a in range(max(0,L-1024), L, 2):
        h=d[a]|d[a+1]<<8
        if h&0xF800==0x4800 and ((a+4)&~3)+(h&0xFF)*4==L: r.append(a)
    return r
def locate(off, win=0x200):
    votes = collections.Counter()
    for a, L, v in ldr_lits(OLD, off - win, off + win):
        s = strof(OLD, v)
        if not s or len(s) < 4: continue
        for p, h in code_refs_to_content(NEW, s, CODE_NEW):
            for site in ldr_sites(NEW, p):
                k = site - (a - off)
                votes[k & ~0x3F] += 1
                print('  old %X lit %r -> new site %X (implied %X)' % (a, dec(s[:-1])[:30], site, k))
    return votes
if __name__ == '__main__':
    for x in sys.argv[1:]:
        v = locate(int(x, 16))
        print(x, [(hex(k), c) for k, c in v.most_common(5)])
