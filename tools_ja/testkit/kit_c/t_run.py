"""ランニングシューズ（kit_c #12）：B を おして 走る はやさ（1 マスの フレーム数）と つれあるきの ポケモンの おくれ。
   外（ステート home の マサラタウン）と 家の 中（38,0）で はかる。python3 t_run.py base jp"""
from lib import *
import sys
vers = tuple(sys.argv[1:]) or ('base',)
OBJ = 0x200495c

def follower(g):
    for i in range(16):
        o = OBJ + 0x24 * i
        if g.r8(o) & 1 and g.r8(o + 8) == 254:
            return o

def measure(m, t, key, n=72):
    g = m.G[t]
    fo = follower(g)
    g.hold(key)
    xs = []; lag = 0; fq = []
    for i in range(n):
        g.run(1)
        p = m.pos(t)
        xs.append(p)
        if fo:
            q = struct.unpack('<hh', m.rd(t, fo + 0x10, 4))
            lag = max(lag, abs(p[0] - q[0]) + abs(p[1] - q[1]))
            fq.append(q)
    g.hold('none'); g.run(40)
    ch = [i for i in range(1, n) if xs[i] != xs[i - 1]]
    d = [b - a for a, b in zip(ch, ch[1:])]
    fc = [i for i in range(1, len(fq)) if fq[i] != fq[i - 1]]
    fd = [b - a for a, b in zip(fc, fc[1:])]
    end = (abs(xs[-1][0] - fq[-1][0]) + abs(xs[-1][1] - fq[-1][1])) if fq else None
    return d, 'つれあるき', fd, 'いちばん はなれた', lag, 'さいご', end

for where in ('out', 'in'):
    m = M('home', vers, 'run_' + where)
    m.run(30)
    if where == 'in':
        m.warp(38, 0, 5, 5, wait=300)
    for t in vers:
        r1 = measure(m, t, 'b,left', 48) if where == 'in' else measure(m, t, 'b,right')
        print(where, t, 'B+→/←（1マスの フレーム, つれあるきの いちばん はなれた マス）', r1)
    fs = m.keys('.')
    m.close()
