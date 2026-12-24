import sys,struct,re; sys.path.insert(0,'/tmp/fixfa'); sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
from fa import *
from charmap import enc
fs=[]
for nm in sys.argv[1].split(','):
    g=G('jp','team'); g.run(300)
    ram=g.rd(0x2020000,0x30000)
    for sp in ('ミュウツー','レックウザ'):
        for m in re.finditer(re.escape(enc(sp)+b"\xff"),ram):
            a=0x2020000+m.start()
            for i,b in enumerate((enc(nm)+b'\xff'*10)[:10]): g.w8(a+i,b)
    g.keys('S D A w60 RB w200 L w30 S w60'); fs.append(g.sh('bxn_%d'%len(fs)))
    g.close()
big(fs,'/tmp/fixfa/_bxn.png',3,2)
