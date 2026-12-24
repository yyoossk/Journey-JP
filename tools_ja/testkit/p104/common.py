import sys, struct, json, re
sys.path.insert(0, '/home/claude/Journey-JP/tools_ja')
from charmap import enc, dec
OLD = open('/home/claude/Journey-JP/roms/journey.gba','rb').read()
NEW = open('/home/claude/Journey-JP/roms/journey_v104.gba','rb').read()
AM = json.load(open('/home/claude/Journey-JP/work/addrmap.json'))
def amap(a):
    v = AM['map'].get('0x%X' % a)
    return v
def s_at(d, o, n=200):
    e = d.find(b'\xff', o, o + n)
    return dec(d[o:e]) if e >= 0 else None
import numpy as np
_A = {}
def ptrs_to(d, o, aligned=True):
    key = id(d)
    if key not in _A:
        _A[key] = np.frombuffer(d[:len(d)//4*4], dtype=np.uint32)
    a = _A[key]
    r = (np.nonzero(a == 0x08000000 + o)[0] * 4).tolist()
    if not aligned:
        p = struct.pack('<I', 0x08000000 + o); i = d.find(p); r = []
        while i >= 0: r.append(i); i = d.find(p, i+1)
    return r
def findall(d, b, lo=0, hi=None):
    r=[]; i=d.find(b, lo, hi)
    while i>=0: r.append(i); i=d.find(b,i+1,hi)
    return r
