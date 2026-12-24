import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *
v=sys.argv[1]; g=G(v,'intro2'); g.run(30)
for i in range(6): g.pk('b',1,20)
g.pk('start',1,40); g.pk('a',1,60)
for i in range(40):
    g.pk('a',1,70); g.sh('cs3_%02d'%i)
g.st('intro3')
print(v,hex(g.r32(0x3006a1c)))
