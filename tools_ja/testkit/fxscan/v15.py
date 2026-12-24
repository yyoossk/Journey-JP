import sys,struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA('/tmp/fx2.gba')
g.load_state('/tmp/fxscan/menu.ss')
for k,i in enumerate([687,655,656,689,925,928,962,963,964,966,638]):
    g.w16(0x20145f8+4*k,i); g.w16(0x20145fa+4*k,0xAC65)
for k,i in enumerate([117,118,119,483,484,142,820,126,79]):
    g.w16(0x2014450+4*k,i); g.w16(0x2014452+4*k,0xAC65)
for k in range(4): g.press('UP'); g.run(10)
g.press('A'); g.run(120)
g.shot('sh/q0.png')
for k in range(1,13): g.press('LEFT'); g.run(30); g.shot('sh/q%d.png'%k)
g.close()
