import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *
v=sys.argv[1]; g=G(v,'menu0')
for pg in range(7):
    for it in range(14):
        g.sh('op%d_%02d'%(pg,it)); g.pk('down',1,20)
    g.pk('r',1,40)
