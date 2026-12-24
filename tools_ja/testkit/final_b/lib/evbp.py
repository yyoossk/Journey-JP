import sys; sys.path.insert(0,'/tmp/final_b/lib'); from j import *
sp=int(sys.argv[1])
j=J('/tmp/final_b/ft/pt%d.ss'%sp); additem(j,213,3); j.run(200)
for k in ['start','down','a']: j.press(k,60 if k!='a' else 80)
for k in ['right']*5: j.press(k,40)
j.press('a',40); j.press('a',40); j.save('/tmp/final_b/_pre%d.ss'%sp)
for at in (0x81efad6,0x81efada,0x81efae4):
    j.load('/tmp/final_b/_pre%d.ss'%sp); j.g.hold('a')
    h=j.g.bp(at,40000000,'/tmp/final_b/_bp.txt'); j.g.hold('none')
    print(sp,hex(at),h,open('/tmp/final_b/_bp.txt').read().strip())
