import sys,os; sys.path.insert(0,'/tmp/colon/lib'); from j import *
tag=sys.argv[1]
j=J('/tmp/final_a/ss/team.jp.ss')
j.warp(46,4,12,4,wait=300)
for _ in range(20):
    if j.ow(): break
    j.run(60)
print(j.loc())
j.face('up'); j.press('a',120)
for k in range(10):
    j.shot('%s_%02d'%(tag,k)); j.press('a',90)
