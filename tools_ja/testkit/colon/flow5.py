import sys,os; sys.path.insert(0,'/tmp/colon/lib'); from j import *
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja'); from charmap import dec
j=J(sys.argv[3] if len(sys.argv)>3 else '/tmp/final_a/ss/team.jp.ss')
j.g.rwatch('/tmp/colon/rw5.txt')
for i,k in enumerate(sys.argv[1].split()):
    if k.startswith('w'): j.run(int(k[1:])); continue
    j.press(k,40); j.shot('%s_%02d'%(sys.argv[2],i))
j.g.rlog('/tmp/colon/rl_%s.txt'%sys.argv[2])
d=open('/home/claude/Journey-JP/roms/journey_v104.gba','rb').read()
R=[tuple(int(x,16) for x in l.split()) for l in open('/tmp/colon/rw5.txt')]
hit=set()
for l in open('/tmp/colon/rl_%s.txt'%sys.argv[2]):
    p=l.split()
    if len(p)<2: continue
    a=int(p[1],16)
    for lo,hi in R:
        if lo<=a<=hi: hit.add(lo)
for lo in sorted(hit): o=lo-0x8000000; print(sys.argv[2],hex(o),repr(dec(d[o:d.index(b'\xff',o)])))
