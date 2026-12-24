import sys,os; sys.path.insert(0,'/tmp/colon/lib'); from j import *
j=J('/tmp/final_a/ss/team.jp.ss')
j.script(bytes([0x25,0x8c,0x02,0x27,0x02]))
for k in range(4):
    j.run(60); j.shot('f2_%02d'%k)
