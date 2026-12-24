from boot import *
S={l.split()[0]:int(l.split()[1],16)+0x8000001 for l in open('/tmp/sv5/syms.txt')}
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/tbx.sav'); g.load_state('/tmp/sv5/n6.ss'); g.run(2)
st=g.r32(0x30054E0); P=0x2036130
cnt=lambda b:int(g.call(S['CountMonsInBox'],b).split()[0],16)
for p in range(30): g.call(S['SetBoxMonAt'],13,p,P)
g.w8(st,13)
r=g.call(0x81ebaa1,P); print('ret',r,'box',g.r16(0x200482c),'pos',g.r16(0x200482a),'c15',cnt(15))
for p in range(30): g.call(S['SetBoxMonAt'],21,p,P)
g.w8(st,21)
r=g.call(0x81ebaa1,P); print('ret',r,'box',g.r16(0x200482c),'pos',g.r16(0x200482a),'c0',cnt(0))
print('full?', g.call(S['Box21_BoxesFull']))
