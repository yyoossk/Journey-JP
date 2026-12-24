import sys,struct; sys.path.insert(0,'/tmp/fixfa'); sys.path.insert(0,'/home/claude/Journey-JP/tools_ja'); from fa import *
from charmap import enc
g=G(sys.argv[1],'team'); g.run(300)
ram=g.rd(0x2020000,0x30000)
nm=enc('ミュウツー') if sys.argv[1]=='jp' else enc('MEWTWO',jp=False)
k=ram.find(nm); print(hex(0x2020000+k) if k>=0 else k)
a=0x2020000+k
new=enc(sys.argv[2]) ; new=(new+b'\xff'*10)[:10]
for i,b in enumerate(new): g.w8(a+i,b)
g.keys('S D A w60 A w30 A w200'); g.sh('nick')
