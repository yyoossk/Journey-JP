import sys,struct; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA('/home/claude/Journey-JP/roms/journey_v105.gba',sav='/tmp/final_c/sav/_p.sav'); g.load_state('/tmp/final_c/ss/e_en.ss')
for p in (0x200a368,0x20265d4,0x202d964,0x2025a7c,0x2023f78):
    print(hex(p), g.read(p,24,tmp='/tmp/final_c/_p3.bin').hex())
ew=g.read(0x2000000,0x40000,tmp='/tmp/final_c/_p1.bin')
import re
for m in re.finditer(bytes([0xBB,0xD5,0xFF]),ew): print('name at',hex(0x2000000+m.start()))
