import struct,sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
from charmap import dec
def items(f,B):
    d=open(f,'rb').read(); out=[]
    i=0
    while True:
        o=B+48*i
        nm=struct.unpack_from('<I',d,o+0x14)[0]
        if not (0x8000000<=nm<0xA000000): break
        out.append((i,dec(d[nm-0x8000000:nm-0x8000000+30].split(b'\xff')[0])))
        i+=1
    return d,out
