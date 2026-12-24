import sys; sys.path.insert(0,'/tmp/fixfa'); from fa import *
for t in (0x82731C8,0x823F938,0x8275224):
    g=G('jp','team'); g.run(300); g.keys('S D A w60 RB w200 L w30')
    g.hold('start'); g.run(6); g.hold('none')
    print(hex(t),g.bp(t, 20000000, '/tmp/fixfa/b7.txt')); print(open('/tmp/fixfa/b7.txt').read()[:600]); g.close()
