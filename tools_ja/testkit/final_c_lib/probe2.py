import sys,struct; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA('/home/claude/Journey-JP/roms/journey_v105.gba',sav='/tmp/final_c/sav/_p.sav'); g.load_state('/tmp/final_c/ss/e_en.ss')
iw=g.read(0x3000000,0x8000,tmp='/tmp/final_c/_p2.bin')
for o in range(0,0x8000,4):
    v=struct.unpack_from('<I',iw,o)[0]
    if 0x2000000<=v<0x2040000: print('  iw',hex(0x3000000+o),hex(v))
