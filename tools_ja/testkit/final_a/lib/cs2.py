import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *
v=sys.argv[1]; g=G(v,'intro40'); g.run(30)
g.pk('right',{'jp':3,'en':2}[v],30)
for r in range(3):
    g.pk('down',1,30); g.sh('csd%d'%r)
    g.pk('right',1,30); g.sh('csd%dr'%r)
g.pk('down',1,30); g.sh('csd3')
g.pk('a',1,60); g.sh('csc')
for i in range(45):
    g.pk('a',1,70); g.sh('cso%02d'%i)
g.st('intro2')
print(v,hex(g.r32(0x3006a1c)))
