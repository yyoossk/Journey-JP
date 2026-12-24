import struct
SB1P=0x30054DC; SB2P=0x30054D8; STP=0x30054E0
def key(g): return g.r16(g.r32(SB2P)+0xAC)
def slot_addr(g,pocket,i):
    sb1=g.r32(SB1P)
    if pocket=='items':
        return sb1+0x560+4*i if i<30 else sb1+0x1A94+4*(i-30)
    if pocket=='tm':
        return sb1+0x690+4*i if i<64 else sb1+0x36A4+4*(i-64)
def setslot(g,pocket,i,item,qty):
    a=slot_addr(g,pocket,i); k=key(g)
    g.w16(a,item); g.w16(a+2,(qty^k)&0xFFFF)
