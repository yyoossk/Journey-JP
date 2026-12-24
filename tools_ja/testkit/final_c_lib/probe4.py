import sys,struct; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA('/home/claude/Journey-JP/roms/journey_v105.gba',sav='/tmp/final_c/sav/_p.sav'); g.load_state('/tmp/final_c/ss/e_en.ss')
print('sb1?',g.read(0x2038334,16,tmp='/tmp/final_c/_p3.bin').hex())
print('party',g.read(0x2005560,16,tmp='/tmp/final_c/_p3.bin').hex())
iw=g.read(0x3000000,0x8000,tmp='/tmp/final_c/_p2.bin')
# gMain: two ROM function ptrs (cb1,cb2) consecutive
for o in range(0,0x8000-8,4):
    a,b=struct.unpack_from('<II',iw,o)
    if 0x8000000<a<0x8400000 and 0x8000000<b<0x8400000 and a&1 and b&1: print(hex(0x3000000+o),hex(a),hex(b))
