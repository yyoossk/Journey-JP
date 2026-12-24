import sys,struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1])
g.load_state('/tmp/fxscan/menu.ss')
ids=[int(x) for x in sys.argv[2].split(',')]
for k,i in enumerate(ids):
    g.w16(0x20144c8+4*k,i); g.w16(0x20144ca+4*k,0xAC65)
print(g.read(0x20144c8,24).hex())
for k in range(4): g.press('UP'); g.run(10)
g.press('A'); g.run(120)
print(g.read(0x20144c8,24).hex())
for k in range(8): g.press('RIGHT'); g.run(30)
g.shot('sh/t.png')
g.close()
