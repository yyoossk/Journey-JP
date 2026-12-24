import sys,struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
EN='/home/claude/Journey-JP/roms/journey_v104.gba'; JP='/tmp/jp104_a.gba'
sav=sys.argv[1]; tag=sys.argv[2]
for nm,rom in (('en',EN),('jp',JP)):
    g=GBA(rom,sav)
    g.run(600)
    for i in range(12):
        g.press('A',6,60); g.run(60)
        g.shot('/tmp/pb/%s_%s_%02d.png'%(tag,nm,i))
    g.run(200)
    g.save_state('/tmp/pb/%s_%s.ss'%(tag,nm))
    sb=g.r32(0x30054dc); print(nm, g.read(sb,8).hex())
    g.close()
