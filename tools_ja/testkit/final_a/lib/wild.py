import sys,random; sys.path.insert(0,'/tmp/final_a/lib'); from j import *
from fa import big
st,name=sys.argv[1],sys.argv[2]
j=J('/tmp/final_a/ss/%s.jp.ss'%st)
w,h,M=j.layout(); 
random.seed(1)
for i in range(400):
    if j.g.r32(CB2)==0x808e799 or (j.g.r32(CB2)!=CB2_OW): break
    j.step(random.choice(['up','down','left','right']))
print('cb2',hex(j.g.r32(CB2)),i,j.pos())
fs=[]
for k in range(60):
    j.g.run(20); fs.append(j.shot('%s_%02d'%(name,k)))
    j.press('a',30)
    if j.ow() and k>5: break
big(fs,'/tmp/final_a/pairs/_%s.png'%name,cols=6,scale=1)
j.save('/tmp/final_a/ss/%s_after.jp.ss'%name)
