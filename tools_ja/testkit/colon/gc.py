import sys,os; sys.path.insert(0,'/tmp/colon/lib'); from j import *
tag=sys.argv[1]
j=J('/tmp/final_a/ss/team.jp.ss')
j.warp(44,14,16,17,wait=300)
for _ in range(20):
    if j.ow(): break
    j.run(60)
print(tag,j.loc(),j.ow())
j.shot('%s_w'%tag)
j.face('up'); j.press('a',120)
for k in range(8):
    j.shot('%s_%02d'%(tag,k)); j.press('a',90)
    if k==2: break
j.save('/tmp/colon/s/gc_%s.ss'%tag)
