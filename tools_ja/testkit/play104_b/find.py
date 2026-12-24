import sys,struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA('/tmp/jp104_a.gba'); g.load_state('/tmp/play104_b/t3_jp.ss')
sb=g.r32(0x30054dc); x,y=struct.unpack('<hh',g.read(sb,4,tmp='/tmp/play104_b/_d.bin')); print('pos',x,y)
ew=g.read(0x2000000,0x40000,tmp='/tmp/play104_b/_d.bin')
for o in range(0,len(ew)-0x24,4):
    if ew[o]&1 and struct.unpack_from('<hh',ew,o+0x10)==(x+7,y+7) and ew[o+8]==0xff:
        print('obj?',hex(0x2000000+o))
iw=g.read(0x3000000,0x8000,tmp='/tmp/play104_b/_d.bin')
hdr=g.r32(0x2005298)
for o in range(0,len(iw)-12,4):
    w,h,p=struct.unpack_from('<iiI',iw,o)
    if 10<w<300 and 10<h<300 and 0x2000000<=p<0x2040000: print('layout?',hex(0x3000000+o),w,h,hex(p))
