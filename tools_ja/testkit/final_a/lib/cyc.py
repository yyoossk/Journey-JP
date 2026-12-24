import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *
v=sys.argv[1]; g=G(v,'menu0'); g.run(30)
for it in range(13):
    for k in range(8):
        g.pk('right',1,20); g.sh('cy0_%02d_%d'%(it,k))
    g.pk('down',1,20)
g.pk('r',1,40); g.pk('r',1,40); g.pk('r',1,40); g.pk('r',1,40)
g.run(30)
for it in range(13):
    for k in range(3):
        g.pk('right',1,20); g.sh('cy4_%02d_%d'%(it,k))
    g.pk('down',1,20)
