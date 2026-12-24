import sys,struct; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *
v=sys.argv[1]; e=G(v,sav='/tmp/final_a/sav/corrupt.sav'); e.run(500)
for i in range(4): e.pk('a',1,60); e.sh('cr%d'%i)
