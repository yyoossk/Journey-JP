import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *
v=sys.argv[1]; g=G(v,{'jp':'team','en':'t105'}[v]); 
for i in range(4): g.pk('b',1,30)
g.run(200)
g.pk('start',1,80); g.sh('sm00')
for i in range(12): g.pk('down',1,25); g.sh('sm%02d'%(i+1))
g.pk('select',1,90); g.sh('sum00')
for i in range(8): g.pk('down',1,25); g.sh('sum%02d'%(i+1))
g.pk('a',1,60); g.sh('sumA')
for i in range(4): g.pk('down',1,25); g.sh('sumA%d'%i)
