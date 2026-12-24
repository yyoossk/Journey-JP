import sys; sys.path.insert(0,'/tmp/final_a/lib'); from j import *
from fa import big
j=J('/tmp/final_a/ss/v39_4.jp.ss')
for i in range(4): j.press('b',30)
j.g.hold('down'); j.g.run(40); j.g.hold('none'); j.g.run(200)
print(j.loc(), j.ow())
j.save('/tmp/final_a/ss/vout.jp.ss')
g=j.g; s1=j.sb1(); k=g.r32(g.r32(SB2P)+0xAC)
print('steps',g.r32(s1+0x1590+20)^k)
g.w32(s1+0x1590+20,498^k)
fs=[]
for d in ('down','up','down','up'):
    j.step(d); fs.append(j.shot('as_%s'%len(fs)))
    for t in range(6):
        g.run(20); fs.append(j.shot('as_%d'%len(fs)))
print('steps',g.r32(s1+0x1590+20)^k, j.pos())
big(fs,'/tmp/final_a/pairs/_as.png',cols=7,scale=1)
