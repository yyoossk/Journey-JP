from f import *
m=M('eg3',('jp','e5'),'eg6')
m.script(b'\x7a'+struct.pack('<H',4)); m.run(200); m.keys('B B .')
for t in m.vers: print(t,m.G[t].r8(V[t]['count']))
# set friendship(egg cycles) of slot 4 to 0
for t,g in m.G.items():
    n=g.r8(V[t]['count'])-1; a=V[t]['party']+100*n
    md=bytearray(m.rd(t,a,100)); pid,otid=struct.unpack_from('<II',md,0)
    key=pid^otid if t!='e5' else pid^otid
    raw=bytearray(48)
    for k in range(12): struct.pack_into('<I',raw,4*k,struct.unpack_from('<I',md,0x20+4*k)[0]^(key if (t!='e5' or k<9) else 0))
    if t=='e5': p0=0
    else: p0=ORDER[0][pid%24]
    print(t,'species',struct.unpack_from('<H',raw,12*p0)[0]&0x7ff,'friend',raw[12*p0+9])
    raw[12*p0+9]=0
    ck=0
    for k in range(24): ck+=struct.unpack_from('<H',raw,2*k)[0]
    g.w16(a+0x1C,ck&0xFFFF)
    for k in range(12): g.w32(a+0x20+4*k,struct.unpack_from('<I',raw,4*k)[0]^(key if (t!='e5' or k<9) else 0))
m.save('eg6')
m.flush('eg6')
