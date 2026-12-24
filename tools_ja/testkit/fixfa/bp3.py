import sys; sys.path.insert(0,'/tmp/fixfa'); from fa import *
g=G(sys.argv[1],'team'); g.run(300); g.keys('S A w120 A w120 R w60')
g.press('right',6,10)
for a in (0x81E4B6C,0x81E4B88,0x81E4BAE,0x81E4BB4,0x81E4BD4):
    g.load_state if False else None
print(g.bp(0x81E4B88, 3000000, '/tmp/fixfa/b.txt'), open('/tmp/fixfa/b.txt').read())
