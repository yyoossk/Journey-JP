import sys,struct,numpy as np
d=open(sys.argv[1],'rb').read()
a=np.frombuffer(d,dtype='<u4')
for t in sys.argv[2:]:
    t=int(t,16)
    al=[hex(i*4) for i in np.nonzero(a==0x08000000+t)[0]]
    # unaligned
    p=struct.pack('<I',0x08000000+t); un=[]; i=d.find(p)
    while i>=0:
        if i%4: un.append(hex(i))
        i=d.find(p,i+1)
    print(hex(t),'aligned',al,'unaligned',un[:10])
