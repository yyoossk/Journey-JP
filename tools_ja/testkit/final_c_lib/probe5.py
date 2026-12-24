import sys,struct; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
J=GBA('/tmp/jpfinal1.gba',sav='/tmp/final_c/sav/_p.sav'); J.load_state('/tmp/final_c/ss/e_jp.ss')
h=J.read(0x2005298,0x1c,tmp='/tmp/final_c/_p3.bin'); print('jp hdr',h.hex())
lay=struct.unpack_from('<I',h,0)[0]; print('jp lay',J.read(lay,8,tmp='/tmp/final_c/_p3.bin').hex())
print('jp obj0',J.read(0x200495c,0x24,tmp='/tmp/final_c/_p3.bin').hex())
print('jp lay3002818',J.read(0x3002818,12,tmp='/tmp/final_c/_p3.bin').hex())
g=GBA('/home/claude/Journey-JP/roms/journey_v105.gba',sav='/tmp/final_c/sav/_p.sav'); g.load_state('/tmp/final_c/ss/e_en.ss')
ew=g.read(0x2000000,0x40000,tmp='/tmp/final_c/_p1.bin')
rom=open('/home/claude/Journey-JP/roms/journey_v105.gba','rb').read()
for o in range(0,0x40000-0x1c,4):
    p=struct.unpack_from('<IIII',ew,o)
    if all(0x8000000<=x<0xA000000 for x in p[:2]) and p[0]&3==0:
        L=p[0]-0x8000000
        w,hh=struct.unpack_from('<ii',rom,L)
        if (w,hh)==struct.unpack('<ii',J.read(lay,8,tmp='/tmp/final_c/_p3.bin')): print('en hdr?',hex(0x2000000+o),[hex(x) for x in p])
# player obj: find obj with x,y = jp coords
jx=J.read(0x200495c+0x10,4,tmp='/tmp/final_c/_p3.bin')
iw=g.read(0x3000000,0x8000,tmp='/tmp/final_c/_p2.bin')
for o in range(0,0x40000-4,4):
    if ew[o:o+4]==jx: print('pos match ew',hex(0x2000000+o-0x10))
