from f import *
import f as F
def setexp(m,t,slot,exp):
    g=m.G[t]; a=V[t]['party']+100*slot
    md=bytearray(m.rd(t,a,100)); pid,otid=struct.unpack_from('<II',md,0); key=pid^otid
    raw=bytearray(48)
    for k in range(12): struct.pack_into('<I',raw,4*k,struct.unpack_from('<I',md,0x20+4*k)[0]^(key if (t!='e5' or k<9) else 0))
    p0=0 if t=='e5' else ORDER[0][pid%24]
    struct.pack_into('<I',raw,12*p0+4,exp)
    ck=0
    for k in range(24): ck+=struct.unpack_from('<H',raw,2*k)[0]
    g.w16(a+0x1C,ck&0xFFFF)
    for k in range(12): g.w32(a+0x20+4*k,struct.unpack_from('<I',raw,4*k)[0]^(key if (t!='e5' or k<9) else 0))
m=M('home',('jp','e5'),'mv')
for t,g in m.G.items():
    b=mkmon(m,t,0,4,[10,45,52,33],0,lvl=7)
    for i in range(0,100,4): g.w32(V[t]['party']+i,struct.unpack_from('<I',b,i)[0])
    setexp(m,t,0,313)
m.warp(37,22,20,10,wait=200); m.keys('B B')
wild(m,19,5); m.run(500)
fs={}
for t,g in m.G.items():
    out=[]
    for k in range(60):
        for e in (1,):
            b2=V[t]['bmons']+0x8c*e
            if g.r16(b2+0x2A)>1: g.w16(b2+0x2A,1)
        g.press('a',6,20); g.run(50)
        f='%s/mv_%s_%03d.png'%(SH,t,k); g.shot(f); out.append(f)
        if m.in_ow(t) and k>5: break
    fs[t]=out
n=max(len(v) for v in fs.values())
sheet([[fs[t][k] if k<len(fs[t]) else None for t in m.vers] for k in range(n)],SH+'/mv.png',cols=4)
