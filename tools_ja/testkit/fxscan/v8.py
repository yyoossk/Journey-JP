import sys,struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
sets=[[117,118,119,483,484,142],[820,722,874,79,80,126],[655,656,687,689,925,928],[962,963,964,966,638,529]]
for si,ids in enumerate(sets):
    g=GBA('/tmp/fxscan/test.gba')
    g.load_state('/tmp/fxscan/menu.ss')
    for k,i in enumerate(ids):
        g.w16(0x20144c8+4*k,i); g.w16(0x20144ca+4*k,0xAC65)
    for k in range(4): g.press('UP'); g.run(10)
    g.press('A'); g.run(120)
    for k in range(8): g.press('RIGHT'); g.run(30)
    g.shot('sh/c%d_0.png'%si)
    for j in range(1,6):
        g.press('DOWN'); g.run(20); g.shot('sh/c%d_%d.png'%(si,j))
    g.close()
