import sys,struct; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA('/home/claude/Journey-JP/roms/journey_v105.gba',sav='/tmp/final_c/sav/_p.sav'); g.load_state('/tmp/final_c/ss/e_en.ss')
def snap():
    iw=g.read(0x3000000,0x8000,tmp='/tmp/final_c/_p2.bin')
    return {o:struct.unpack_from('<I',iw,o)[0] for o in range(0,0x8000,4)}
a=snap(); g.press('start'); g.run(40); g.press('a'); g.run(120); b=snap()
for o in a:
    if a[o]!=b[o] and 0x8000000<a[o]<0x8400000 and 0x8000000<b[o]<0x8400000: print(hex(0x3000000+o),hex(a[o]),hex(b[o]))
g.shot('/tmp/final_c/_p7.png')
