import struct,sys
R=0x08000000
def u16(d,o):return struct.unpack_from('<H',d,o)[0]
def u32(d,o):return struct.unpack_from('<I',d,o)[0]
def cond(d,p):
    out=[]
    o=p-R
    for k in range(40):
        c=d[o:o+8]; out.append(c.hex())
        if u16(d,o)==0x27: break
        o+=8
    return tuple(out)
def table(d,p):
    if p==0: return None
    o=p-R; rows=[]
    for k in range(64):
        m=u16(d,o)
        if m==0xFFFF: break
        par,t,pad,c=struct.unpack_from('<HHHI',d,o+2)
        rows.append((m,par,t,pad,cond(d,c) if c else None))
        o+=12
    return tuple(rows)
LAY={'v104':(0x9C53AC-0x2C-0x108,0x93FE64,0x8D8298),'v105':(0xACE4C0-0x2C-0x108,0xF7CB1C,0xF69E14)}
def dump(d,lay,N=0x625):
    gsi,t16,t32=lay
    res={}
    for s in range(N):
        g=table(d,u32(d,gsi+0x108*s+0xA0))
        i=u16(d,t16+2*s)
        j=table(d,u32(d,t32+4*i)) if i else 'idx0'
        res[s]=(g,i,j)
    return res
