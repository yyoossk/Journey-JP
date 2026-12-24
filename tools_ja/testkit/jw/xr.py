from h import *
import struct
def ldr_refs(d, pool, lo=None, hi=None):
    """thumb ldr rX,[pc,#imm] pointing to pool"""
    out=[]
    lo = lo if lo is not None else max(0,pool-1024)
    for a in range(lo, pool, 2):
        h=struct.unpack_from('<H',d,a)[0]
        if h>>11==0b01001:
            t=((a+4)&~3)+(h&0xff)*4
            if t==pool: out.append(a)
    return out
def bl_callers(d, target, lo=0, hi=0x2a9000):
    out=[]
    for a in range(lo, hi-4, 2):
        h1,h2=struct.unpack_from('<HH',d,a)
        if h1>>11==0b11110 and h2>>11==0b11111:
            off=((h1&0x7ff)<<12)|((h2&0x7ff)<<1)
            if off&0x400000: off-=0x800000
            if a+4+off==target: out.append(a)
    return out
def branch_targets(d, lo, hi, scan_lo, scan_hi):
    """find branches (b, bcc, bl) in scan range targeting [lo,hi)"""
    out=[]
    for a in range(scan_lo, scan_hi, 2):
        h=struct.unpack_from('<H',d,a)[0]
        t=None
        if h>>12==0xD and (h>>8)&0xF<0xE:
            off=h&0xff
            if off&0x80: off-=0x100
            t=a+4+off*2
        elif h>>11==0b11100:
            off=h&0x7ff
            if off&0x400: off-=0x800
            t=a+4+off*2
        elif h>>11==0b11110:
            h2=struct.unpack_from('<H',d,a+2)[0]
            if h2>>11==0b11111:
                off=((h&0x7ff)<<12)|((h2&0x7ff)<<1)
                if off&0x400000: off-=0x800000
                t=a+4+off
        if t is not None and lo<=t<hi: out.append((hex(a),hex(t)))
    return out
