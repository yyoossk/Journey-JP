import sys,struct; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *
e=G(sys.argv[1],sav='/tmp/v104/t.sav'); e.run(500)
for i in range(6): e.pk('a',1,60); e.sh('tb%d'%i)
e.run(200); e.sh('tb9'); e.st('t105x')
