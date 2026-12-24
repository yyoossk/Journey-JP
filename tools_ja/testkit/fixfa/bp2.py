import sys; sys.path.insert(0,'/tmp/fixfa'); from fa import *
g=G(sys.argv[1],'team'); g.run(300); g.keys('S A w120 A w120 R w60')
g.press('right',6,10)
print(g.bp(0x823FA4C, 4000000, '/tmp/fixfa/bp2.txt'))
print(open('/tmp/fixfa/bp2.txt').read())
