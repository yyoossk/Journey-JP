from duo import *
d=Duo('r5')
print(d.walkto((24,37))); d.snap('t2a'); print(d.pos(1), hex(d.layout(1)[2][(37+7)*d.layout(1)[0]+24+7]))
