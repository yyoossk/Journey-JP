import struct,sys
def sectors(d):
    out=[]
    for s in range(32):
        b=d[s*0x1000:(s+1)*0x1000]
        sid,ck,sig,cnt=struct.unpack_from('<HHII',b,0xFF4)
        out.append((s,sid,ck,hex(sig),cnt))
    return out
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read(); print(len(d))
    for x in sectors(d): print(x)

L4=[(0,0xf80)]+[(i*0xf80,0xf80) for i in range(4)]+[(i*0xf80,0xf80) for i in range(8)]+[(0x7c00,0x960)]
def slot(d):
    best={}
    for s in range(28):
        b=d[s*0x1000:(s+1)*0x1000]
        sid,ck,sig,cnt=struct.unpack_from('<HHII',b,0xFF4)
        if sig!=0x8012025: continue
        best.setdefault(cnt,{})[sid]=b
    c=max(best); return c,best[c]
def blocks(d,last=0x960):
    c,sec=slot(d)
    sb2=sec[0][:0xf80]
    sb1=b''.join(sec[i][:0xf80] for i in range(1,5))
    st=b''.join(sec[i][:0xf80] for i in range(5,14))
    sb3=b''.join(sec[i][0xf80:0xf80+116] for i in range(14))
    return c,sb2,sb1,st,sb3
