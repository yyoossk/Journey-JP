import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness'); sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
from gba import GBA
from charmap import enc
rom, st, nm, out = sys.argv[1:5]
g=GBA(rom); g.load_state(st)
b=enc(nm)+b'\xff'*10
for i in range(10): g.w8(0x2036130+100+8+i, b[i])
for k,n in (('down',20),('a',90),('down',20),('a',40),('a',10)):
    g.press(k,6,20); g.run(n)
for i in range(45):
    g.run(8)
    if i in (34,38,42): g.shot('%s_%d.png'%(out,i))
g.close()
