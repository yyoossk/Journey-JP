import struct,sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
from charmap import enc
def sp_base(d):
    s=enc('Bulbasaur')+b'\xff'
    i=d.find(s)
    while i>=0:
        b=i-0x2C-0x108
        if d[b+0x108+0x2C:b+0x108+0x2C+9]==s[:9] and d[b+0x2*0x108+0x2C:b+0x2*0x108+0x2C+7]==enc('Ivysaur'): return b
        i=d.find(s,i+1)
def u16list(d,p):
    p-=0x8000000; out=[]
    while True:
        v=struct.unpack_from('<H',d,p)[0]
        if v==0xFFFF: return out
        out.append(v); p+=2
        if len(out)>2000: return None
