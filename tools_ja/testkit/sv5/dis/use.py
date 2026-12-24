import sys,re,bisect
f=sys.argv[1]; L=open(f).read().split('\n')
pools=[int(x,16) for x in sys.argv[2].split(',')]
before=int(sys.argv[3]) if len(sys.argv)>3 else 12
after=int(sys.argv[4]) if len(sys.argv)>4 else 12
for i,l in enumerate(L):
    m=re.search(r'ldr\s+(r\d+), \[pc, #0x([0-9a-f]+)\]',l)
    if not m: continue
    a=int(l.split(':')[0],16)
    t=((a+4)&~3)+int(m.group(2),16)-0x8000000
    if t in pools:
        print('=== pool %X used at %X' % (t,a))
        print('\n'.join(x[:64] for x in L[max(0,i-before):i+after]))
