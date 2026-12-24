import sys,struct; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *
g=G('jp','team2'); d=g.rd(0x2000000,0x40000)
for o in range(0,0x40000,4):
    a,b=struct.unpack_from('<HH',d,o)
    if a==4 and 0<b<0x100 : print(hex(0x2000000+o),hex(b), d[o-8:o+12].hex())
