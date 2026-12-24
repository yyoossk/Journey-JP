import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *
v=sys.argv[1]; g=G(v,'intro40'); g.run(30)
# go to Red: press right until text matches? just cycle: count position by screenshots
g.sh('cs0')
for i in range(8): g.pk('right',1,30); g.sh('csr%d'%i)
