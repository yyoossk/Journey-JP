from duo import *
d=Duo('r5')
o,b,w=events(d); print(o,b,w)
print(approach(d,32,35,'up'))
r=talk_until_free(d,'r5sign')
sheet(r,'/tmp/play104_b/sheet.png')
print(len(r), d.pos(0), d.pos(1))
