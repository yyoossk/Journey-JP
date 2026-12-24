import sys,struct; sys.path.insert(0,'/tmp/fixfa'); sys.path.insert(0,'/home/claude/Journey-JP/tools_ja'); from fa import *
from charmap import enc
v=sys.argv[1]
g=G(v,'team'); g.run(300)
ram=g.rd(0x2020000,0x30000)
nm=enc('ミュウツー') if v=='jp' else enc('MEWTWO',jp=False)
k=ram.find(nm); a=0x2020000+k
new=enc(sys.argv[2]) if v=='jp' else enc(sys.argv[2],jp=False); new=(new+b'\xff'*12)[:10 if v=='jp' else 12]
for i,b in enumerate(new): g.w8(a+i,b)
g.keys('S D A w90'); g.sh('n_party')
g.keys('A w30 A w200'); g.sh('n_sum')
g.keys('B w90 RB w200'); g.sh('n_box')
g.keys('A w60'); g.sh('n_box2')
g.keys('B w30 S w60'); g.sh('n_box3')
