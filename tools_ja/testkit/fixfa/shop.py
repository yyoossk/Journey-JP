import sys; sys.path.insert(0,'/tmp/fixfa'); from fa import *
g=G(sys.argv[1],'shop'); g.run(30)
fs=[]
g.keys('A w60'); fs.append(g.sh('sh0'))
g.keys('A w60'); fs.append(g.sh('sh1'))
g.press('a',6,10)
if sys.argv[1]=='jp':
    print(g.bp(0x848ED10, 600000, '/tmp/fixfa/bsh.txt'), open('/tmp/fixfa/bsh.txt').read()[:300])
g.run(120); fs.append(g.sh('sh2'))
g.keys('D*8 w10'); fs.append(g.sh('sh3'))
g.keys('D*8 w10'); fs.append(g.sh('sh4'))
big(fs,'/tmp/fixfa/_shop_%s.png'%sys.argv[1],5,1)
