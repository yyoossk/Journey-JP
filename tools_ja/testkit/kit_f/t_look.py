from k import *
import sys
m = M('home', ('base',), 'look')
for spec in sys.argv[1:]:
    g, n, x, y = map(int, spec.split(','))
    m.warp(g, n, x, y, wait=200)
    m.keys('.')
    m.load('home')
m.flush('look', 4)
