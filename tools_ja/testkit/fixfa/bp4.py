import sys; sys.path.insert(0,'/tmp/fixfa'); from fa import *
a=int(sys.argv[2],16)
g=G(sys.argv[1],'team'); g.run(300); g.keys('S A w120 A w120 R w60')
g.press('right',6,10)
print(hex(a),g.bp(a, 3000000, '/tmp/fixfa/b%x.txt'%a), open('/tmp/fixfa/b%x.txt'%a).read())
