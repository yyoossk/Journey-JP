import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *
v=sys.argv[1]; g=G(v)
g.run(600)
fs=[]
for i in range(6):
    g.pk('a',1,60); fs.append(g.sh('boot%d'%i))
g.st('menu0'); print(v,[hex(x) for x in (g.r32(0x3006a18),g.r32(0x3006a1c))])
