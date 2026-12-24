import sys; sys.path.insert(0,'/tmp/fixfa'); from fa import *
for t in (0x822FA1C,0x822FAB0,0x822F9FC,0x848ED10):
    g=G('jp','shop'); g.run(30)
    g.keys('A w60 A w60')
    g.hold('a'); g.run(5); g.hold('none')
    n=g.bp(t, 30000000, '/tmp/fixfa/bsh.txt'); print(hex(t),n, open('/tmp/fixfa/bsh.txt').read()[:300]); g.close()
