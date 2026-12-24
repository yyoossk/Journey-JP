import sys,os; sys.path.insert(0,'/tmp/colon/lib'); from j import *
t=sys.argv[1]; j=J('/tmp/final_a/ss/team.jp.ss')
j.press('start',60)
j.press('up',30)
j.shot('op_%s_0'%t); j.press('a',120); j.shot('op_%s_1'%t)
for k in range(2,6):
    for _ in range(6): j.press('down',10)
    j.shot('op_%s_%d'%(t,k))
j.press('r',40); j.shot('op_%s_6'%t); j.press('r',40); j.shot('op_%s_7'%t)
