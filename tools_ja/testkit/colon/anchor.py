import struct,sys
d=open(sys.argv[1],'rb').read()
targets=[int(x,16) for x in sys.argv[2:]]
u=lambda a: struct.unpack_from('<I',d,a)[0]
def scan(lo,hi):
    for a in range(lo,hi,2):
        h=d[a]|d[a+1]<<8
        if (h&0xF800)!=0x4800: continue
        rd=(h>>8)&7; la=((a+4)&~3)+4*(h&0xFF)
        if la+4>len(d): continue
        v=u(la)
        for t in targets:
            off=t-v
            if not (0<off<0x400): continue
            for k in range(1,12):
                b=a+2*k; i=d[b]|d[b+1]<<8
                if (i&0xF800)==0x3000 and ((i>>8)&7)==rd and (i&0xFF)==off: print('anchor',hex(t),'ldr@',hex(a),'base',hex(v),'adds@',hex(b))
                if off<=0xFF and (i&0xF800)==0x3000 and (i&0xFF)==off: pass
                # adds rY, rX, rZ forms ignored
scan(0,0x400000); scan(0x1FF0000,min(len(d),0x2000000))
