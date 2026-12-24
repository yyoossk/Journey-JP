import sys,re,struct
f,rom=sys.argv[1],sys.argv[2]; lits=[int(x,16) for x in sys.argv[3].split(',')]
d=open(rom,'rb').read()
L=open(f).read().split('\n')
for i,l in enumerate(L):
    m=re.search(r'ldr\s+(r\d+), \[pc, #0x([0-9a-f]+)\]',l)
    if not m: continue
    a=int(l.split(':')[0],16)
    t=((a+4)&~3)+int(m.group(2),16)
    if t-0x8000000 in lits: print(l[:60])
