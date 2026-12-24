from boot import *
import sys
S={l.split()[0]:int(l.split()[1],16)+0x8000001 for l in open('/tmp/sv5/syms.txt')}
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav',exe='/tmp/sv5/h/gbah'); g.load_state('/tmp/sv5/n6.ss'); g.run(5); g.cmd('until','81c8ddc',5000000)
for c in sys.argv[1:]:
    parts=c.split(':'); f=parts[0]; args=[int(x,0) for x in parts[1:]]
    print(f, g.call(S[f] if f in S else int(f,16), *args))
print(g.cmd('trap', 20000000, '/tmp/sv5/trap.txt'))
