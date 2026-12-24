import sys; sys.path.insert(0,'/tmp/final_b/lib'); from j import *
sp=int(sys.argv[1]); rom=sys.argv[2]
j=J('/tmp/final_b/ft/pt%d.ss'%sp,rom=rom); additem(j,213,3); j.run(200)
for k in ['start','down','a']: j.press(k,60 if k!='a' else 80)
for k in ['right']*5: j.press(k,40)
j.press('a',40); j.press('a',40); j.press('a',60); j.press('a',300)
j.shot('evfix%d'%sp)
