import sys,struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
def run(tag,base,ids,rights,downs):
    g=GBA('/tmp/fx2.gba')
    g.load_state('/tmp/fxscan/menu.ss')
    for k,i in enumerate(ids):
        g.w16(base+4*k,i); g.w16(base+2+4*k,0xAC65)
    for k in range(4): g.press('UP'); g.run(10)
    g.press('A'); g.run(120)
    for k in range(rights): g.press('RIGHT'); g.run(30)
    g.shot('sh/%s_0.png'%tag)
    for j in range(1,downs): g.press('DOWN'); g.run(20); g.shot('sh/%s_%d.png'%(tag,j))
    g.close()
run('tm',0x20145f8,[687,655,656,689,925,928,962,963,964,966,638],int(sys.argv[1]),11)
run('it',0x2014404,[117,118,119,483,484,142,820,126,79],0,9)
