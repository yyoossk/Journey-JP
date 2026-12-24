import sys,struct; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA('/home/claude/Journey-JP/roms/journey_v105.gba',sav='/tmp/final_c/sav/_p.sav'); g.load_state('/tmp/final_c/ss/e_en.ss')
iw=g.read(0x3000000,0x8000,tmp='/tmp/final_c/_p2.bin')
for o in range(0,0x8000-8,4):
    if struct.unpack_from('<ii',iw,o)==(0x27,0x22): print('lay',hex(0x3000000+o),iw[o:o+12].hex())
print(g.read(0x2003278,0x24,tmp='/tmp/final_c/_p3.bin').hex())
# party count: find 01 just before party candidates
for a in (0x2005568,):
    print(g.read(a-8,0x70,tmp='/tmp/final_c/_p3.bin').hex())
ew=g.read(0x2000000,0x40000,tmp='/tmp/final_c/_p1.bin')
