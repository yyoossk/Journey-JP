import sys,struct,re; sys.path.insert(0,'/tmp/fixfa'); sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
from fa import *
from charmap import enc
fs=[]
for nm in sys.argv[1].split(','):
    g=G('jp','team'); g.run(300)
    ram=g.rd(0x2020000,0x30000)
    for m in re.finditer(re.escape(enc("ミュウツー")+b"\xff"),ram):
        a=0x2020000+m.start()
        for i,b in enumerate((enc(nm)+b'\xff'*10)[:10]): g.w8(a+i,b)
    g.keys('S D A w60 A w30 A w200'); fs.append(g.sh('hd_%d'%len(fs)))
    g.keys('R w60'); fs.append(g.sh('hd_%d'%len(fs)))
    g.keys('R w60'); fs.append(g.sh('hd_%d'%len(fs)))
    g.keys('B w90 RB w200 A w60 A w200'); fs.append(g.sh('hd_%d'%len(fs)))
    g.close()
big(fs,'/tmp/fixfa/_hd.png',4,1)
