import sys; sys.path.insert(0,'/tmp/fixfa'); from fa import *
st=sys.argv[1]
g=G('en',st); g.run(300); g.sh('dxe_%s_0'%st); g.keys('S w60'); g.sh('dxe_%s_1'%st); g.keys('A w120 A w120 R w60 R w60'); g.sh('dxe_%s_2'%st)
