import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *
g=G('e4','t104')
for i in range(20): g.pk('b',1,50)
g.run(300); g.sh('t104b'); g.st('t104')
