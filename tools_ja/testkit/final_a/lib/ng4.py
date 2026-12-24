import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *
g=G('e4'); g.run(600)
for i in range(4): g.pk('a',1,60)
for i in range(6): g.pk('r',1,40)
for i in range(3): g.pk('a',1,60)
# intro: A spam, but char select needs down to confirm; we'll spam A/B/start combos
for i in range(300):
    g.pk('a',1,40)
    if i%20==19:
        g.pk('down',4,20); g.pk('start',1,30)
    if g.r32(0x3006a1c)==0x81c8ddd and i>100: break
print(i,hex(g.r32(0x3006a1c))); g.run(300); g.sh('ng4'); g.st('ng4')
