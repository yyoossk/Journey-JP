import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
def boot(rom,sav,tag,n=12):
    g=GBA(rom,sav=sav)
    g.run(400)
    for i in range(n):
        g.press('A'); g.run(60)
    g.run(200)
    return g
