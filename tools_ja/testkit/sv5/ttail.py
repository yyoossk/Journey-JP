import sys; sys.path.insert(0,'/tmp/sv5')
from boot import *
from collections import Counter
c=Counter()
def run(g,keys,n):
    for i in range(n):
        for k in keys: g.press(k); g.run(30)
g=GBA('/home/claude/Journey-JP/work/journey_jp.gba',sav='/tmp/sv5/w.sav'); g.watch(0x203DB60,0x203FFF0)
g.run(400); run(g,['A'],14); run(g,['B'],10)
g.press('START'); g.run(60); g.press('A'); g.run(200); run(g,['B'],5)
g.wlog('/tmp/sv5/wt1.txt'); g.close()
g=GBA('/home/claude/Journey-JP/work/journey_jp.gba'); g.load_state('/tmp/v104/lor_talk.ss'); g.watch(0x203DB60,0x203FFF0)
run(g,['A'],80); g.wlog('/tmp/sv5/wt2.txt')
for f in ('wt1','wt2'):
    for l in open('/tmp/sv5/%s.txt'%f):
        p=l.split(); c[(p[0],p[1][:6])]+=1
print(c.most_common(20))
