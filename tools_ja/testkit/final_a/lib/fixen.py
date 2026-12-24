import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *
g=G('en','t105')
for i in range(20):
    g.pk('b',1,50)
g.run(300); g.sh('t105b')
g.pk('down',1,20); g.run(100); g.sh('t105c'); g.st('t105')
