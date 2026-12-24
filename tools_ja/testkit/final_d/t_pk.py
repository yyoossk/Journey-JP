from f import *
m=M('craft2a',('jp',),'pk')
for t,g in m.G.items():
    s1=m.sb1(t)
    for base,n in ((0x2000000,0x40000),(0x3000000,0x8000)):
        d=m.rd(t,base,n)
        for o in range(0,n-8,4):
            v=struct.unpack_from('<I',d,o)[0]
            if s1+0x400<=v<s1+0xC00:
                print(t,hex(base+o),hex(v-s1),d[o:o+24].hex())
