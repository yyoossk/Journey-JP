import sys,os; sys.path.insert(0,'/tmp/colon/lib'); from j import *
for st in ['/tmp/final_a/ss/team.jp.ss','/tmp/final_b/jp_tr8.ss','/tmp/final_a/ss/team2.jp.ss','/tmp/final_a/ss/gv850.jp.ss']:
    j=J(st); j.run(5)
    print(st,j.loc(),j.ow(),hex(j.g.r32(CB2)),j.g.r8(0x3002009),j.g.r8(0x3002008))
    j.g.close()
