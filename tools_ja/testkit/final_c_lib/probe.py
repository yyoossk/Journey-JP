import sys,struct; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
for tag,rom in (('jp','/tmp/jpfinal1.gba'),('en','/home/claude/Journey-JP/roms/journey_v105.gba')):
    g=GBA(rom,sav='/tmp/final_c/sav/_p.sav'); g.load_state('/tmp/final_c/ss/e_%s.ss'%tag)
    ew=g.read(0x2000000,0x40000,tmp='/tmp/final_c/_p1.bin'); iw=g.read(0x3000000,0x8000,tmp='/tmp/final_c/_p2.bin')
    nm=bytes([0xBB,0xD5,0xFF]) if tag=='en' else None
    # find party: species 1 Bulbasaur after decode is hard; look for level byte at 0x54 =5 and maxhp; use OT name at +0x14
    print(tag,'SB1',hex(struct.unpack_from('<I',iw,0x54dc)[0]),'SB2',hex(struct.unpack_from('<I',iw,0x54d8)[0]))
    # IWRAM pointers into EWRAM near 0x30054xx
    for o in range(0x5000,0x5800,4):
        v=struct.unpack_from('<I',iw,o)[0]
        if 0x2000000<=v<0x2040000: print('  iw',hex(0x3000000+o),hex(v))
    g.close()
