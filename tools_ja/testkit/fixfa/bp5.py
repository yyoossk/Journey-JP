import sys; sys.path.insert(0,'/tmp/fixfa'); from fa import *
for t in (0x823F938,0x81B0400,0x818B1A4):
    g=G('jp','team'); g.run(300); g.keys('S A w120 A w120 R w60 R w60')
    g.keys('D*30 w20')
    g.hold('down'); g.run(3); g.hold('none')
    print(hex(t),g.bp(t, 1500000, '/tmp/fixfa/b5.txt')); print(open('/tmp/fixfa/b5.txt').read()[:1500]); g.close()
