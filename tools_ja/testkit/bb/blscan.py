import struct,sys
def bl_target(d,a):
    h1,h2=struct.unpack_from('<HH',d,a)
    if h1>>11==0x1E and h2>>11==0x1F:
        off=((h1&0x7FF)<<12)|((h2&0x7FF)<<1)
        if off&0x400000: off-=0x800000
        return a+4+off
def callers(d,target,end):
    return [a for a in range(0,end,2) if bl_target(d,a)==target]
if __name__=='__main__':
    fn=sys.argv[1]; t=int(sys.argv[2],16); end=int(sys.argv[3],16)
    d=open(fn,'rb').read()
    for a in callers(d,t,end):
        # look back for movs r0,#imm within 8 halfwords
        imm=None
        for b in range(a-2,a-16,-2):
            h=struct.unpack_from('<H',d,b)[0]
            if h>>8==0x20: imm=h&0xff; break
        print(hex(a), hex(imm) if imm is not None else None)
