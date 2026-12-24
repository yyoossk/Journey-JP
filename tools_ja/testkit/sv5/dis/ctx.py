import sys,re,struct
f,rom,litv,pat=sys.argv[1],sys.argv[2],int(sys.argv[3],16),sys.argv[4]
d=open(rom,'rb').read()
L=open(f).read().split('\n')
for i,l in enumerate(L):
    m=re.search(r'ldr\s+(r\d+), \[pc, #0x([0-9a-f]+)\]',l)
    if not m: continue
    a=int(l.split(':')[0],16)
    t=((a+4)&~3)+int(m.group(2),16)
    v=struct.unpack_from('<I',d,t-0x8000000)[0]
    if v!=litv: continue
    r=m.group(1)
    for j in range(i+1,min(len(L),i+40)):
        if re.search(pat.replace('RX',r),L[j]):
            print('\n'.join(x[:70] for x in L[max(0,j-14):j+2])); print('-----'); break
