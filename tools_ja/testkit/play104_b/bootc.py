import sys
from duo import *
from gba import GBA
d = Duo.__new__(Duo); d.log=[]
d.G=[GBA(EN,'/tmp/pb/t3c_en.sav'), GBA(JP,'/tmp/pb/t3c.sav')]
d.tmp=[D+'_t%d_%d.bin'%(os.getpid(),i) for i in range(2)]
d.run(600)
for i in range(12):
    d.press('a',1,60)
d.run(300)
print(d.loc(0),d.pos(0),d.loc(1),d.pos(1), d.ow(0), d.ow(1))
d.snap('c_boot'); d.save('c0')
