import sys; sys.path.insert(0,'/tmp/fixfa'); from fa import *
v=sys.argv[1]
g=G(v,'team'); g.run(300); g.pk('start',1,60); g.sh('m0')
