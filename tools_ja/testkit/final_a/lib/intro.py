import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *
v=sys.argv[1]; g=G(v,'menu0'); g.run(30)
for i in range(5): g.pk('r',1,40)
g.sh('sum0'); g.pk('a',1,60)
for i in range(40):
    g.sh('in%02d'%i); g.pk('a',1,70)
g.st('intro40')
print(v,hex(g.r32(0x3006a1c)))
