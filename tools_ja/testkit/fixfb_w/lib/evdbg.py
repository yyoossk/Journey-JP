import sys; sys.path.insert(0,'/tmp/fixfb_w/lib'); from j import *
sp=int(sys.argv[1])
j=J('/tmp/fixfb_w/ft/pt%d.ss'%sp); additem(j,213,3); j.run(200)
for k in ['start','down','a']: j.press(k,60 if k!='a' else 80)
for k in ['right']*5: j.press(k,40)
j.press('a',40); j.press('a',40)
S=0x9C5278+0x108*sp
open('/tmp/fixfb_w/_rw.txt','w').write('%x %x\n'%(S,S+0x108))
print(j.g.rwatch('/tmp/fixfb_w/_rw.txt'))
j.press('a',60)
n=j.g.rlog('/tmp/fixfb_w/_rl%d.txt'%sp); print('reads',n)
j.shot('dbg%d'%sp)
