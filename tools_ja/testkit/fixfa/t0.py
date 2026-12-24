import sys; sys.path.insert(0,'/tmp/fixfa'); from fa import *
for v in ('jp','en'):
    g=G(v,'team'); g.run(60); print(g.sh('team0'))
