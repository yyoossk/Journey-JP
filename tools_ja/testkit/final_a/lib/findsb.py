import sys,struct; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *
j=G('jp','intro3'); sb=j.r32(0x30054dc); d=j.rd(sb,8); print('jp loc',struct.unpack('<hhBB',d[:6]),hex(sb))
e=G('en','intro3'); iw=e.rd(0x3000000,0x8000)
for o in range(0,0x8000,4):
    p=struct.unpack_from('<I',iw,o)[0]
    if 0x2000000<=p<0x2040000:
        dd=e.rd(p,8)
        if dd[4:6]==d[4:6] and dd[0:4]==d[0:4]: print('cand',hex(0x3000000+o),hex(p))
