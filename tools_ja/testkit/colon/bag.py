import sys,os; sys.path.insert(0,'/tmp/colon/lib'); from j import *
j=J('/tmp/final_a/ss/team.jp.ss')
open('/tmp/colon/rw.txt','w').write('08FA76A4 08FA76AE\n')
j.g.rwatch('/tmp/colon/rw.txt')
j.press('start',60); j.shot('bag_0')
for k in sys.argv[1].split():
    j.press(k,60)
j.shot('bag_1')
for p in range(10):
    j.press('right',60); j.shot('bag_p%d'%p)
    for _ in range(12): j.press('down',10)
    j.shot('bag_q%d'%p)
n=j.g.rlog('/tmp/colon/rl.txt'); print('reads',n)
