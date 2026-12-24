from boot import *
import struct,sys
def walk(g,tmp='/tmp/sv5/_hp.bin'):
    m=g.read(0x2000000,0x40000,tmp=tmp)
    # find candidate heap start: block whose prev==self
    for o in range(0,0x40000,4):
        if struct.unpack_from('<H',m,o+2)[0]==0xA3A3:
            p=struct.unpack_from('<I',m,o+8)[0]
            if p==0x2000000+o: start=o; break
    out=[]; o=start; seen=0
    while True:
        f,mg,sz,pv,nx=struct.unpack_from('<HHIII',m,o)
        out.append((0x2000000+o,f&1,sz&0x3FFFF,mg==0xA3A3))
        if mg!=0xA3A3: break
        o=nx-0x2000000; seen+=1
        if o==start or seen>500: break
    return out
if __name__=='__main__':
    g=GBA(sys.argv[1]); g.load_state(sys.argv[2]); g.run(2)
    for b in walk(g): print(hex(b[0]),b[1],hex(b[2]),b[3])
