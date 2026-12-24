import sys; sys.path.insert(0,'/tmp/fixfa'); from fa import *
g=G('jp','team'); g.run(300); g.keys('S D A w60 A w30')
g.press('a',6,10)
print(g.bp(0x823FA4C, 3000000, '/tmp/fixfa/bp1.txt'))
print(open('/tmp/fixfa/bp1.txt').read())
g.run(200); g.sh('bp1')
