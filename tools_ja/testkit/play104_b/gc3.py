import sys
from duo import *
d=Duo('gc2'); d.tagp='gc3'
objs,bgs,warps=events(d)
def play(x,y,name,seq):
    print(name, approach(d,x,y,'up'), d.pos(0), d.pos(1))
    for k,key in enumerate(seq):
        d.press(key,1,60); d.snap('%s_%02d'%(name,k))
    for k in range(12):
        if d.ow(0) and d.ow(1): break
        d.press('b',1,50); d.snap('%s_q%02d'%(name,k))
        if not (d.ow(0) and d.ow(1)): d.press('a',1,50)
slot=[b for b in bgs if (b['x'],b['y'])==(7,18)]
print([ (b['x'],b['y'],hex(b['arg'])) for b in bgs][:12])
play(7,18,'slot',['a','a','a','down','a','a','a','a','down','a','a','a','a','up','a','a','a','a'])
d.save('gc3')
