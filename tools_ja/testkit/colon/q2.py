import sys,os; sys.path.insert(0,'/tmp/colon/lib'); from j import *
for sp in (0xca,0x112,0x135,0x25f):
    j=J('/tmp/final_a/ss/team.jp.ss'); j.g.rwatch('/tmp/colon/rwq.txt')
    j.script(bytes([0x25,sp&0xff,sp>>8,0x27,0x02]))
    for k in range(3): j.run(80); j.shot('q2_%x_%d'%(sp,k))
    print(hex(sp),j.g.rlog('/tmp/colon/rlq_%x.txt'%sp)); j.g.close()
