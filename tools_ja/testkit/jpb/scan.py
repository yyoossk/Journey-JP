import struct,sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
import charmap
def scan(path,end=0x400000):
    d=open(path,'rb').read(); out=[]
    for j in range(0,end-6,2):
        x=d[j]|d[j+1]<<8; y=d[j+2]|d[j+3]<<8; z=d[j+4]|d[j+5]<<8
        if x&0xF800!=0x2000 or y&0xF800!=0x4800: continue
        if z&0xF800!=0xE000: continue
        c=x&0xFF; lit=((j+2+4)&~3)+(y&0xFF)*4
        p=struct.unpack_from('<I',d,lit)[0]-0x8000000
        if not (0<=p<len(d)) or d[p]!=c or d[p+1]==0xFF: continue
        out.append((j,lit,p,charmap.dec(d[p:p+40])))
    return out
for path in sys.argv[1:]:
    print(path)
    for j,lit,p,s in scan(path): print('  code %X lit %X str %X %s'%(j,lit,p,s))
