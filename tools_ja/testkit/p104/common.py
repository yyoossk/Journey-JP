import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct, json, re
sys.path.insert(0, f'{JJP_ROOT}/tools_ja')
from charmap import enc, dec
OLD = open(f'{JJP_ROOT}/roms/journey.gba','rb').read()
NEW = open(f'{JJP_ROOT}/roms/journey_v104.gba','rb').read()
AM = json.load(open(f'{JJP_ROOT}/work/addrmap.json'))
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
