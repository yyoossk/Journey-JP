import sys,struct,re; sys.path.insert(0,'/tmp/fixfa'); sys.path.insert(0,'/home/claude/Journey-JP/tools_ja'); import fa
from fa import *
from charmap import enc
base=open('/tmp/fixfa.gba','rb').read()
fs=[]
for f in [int(x) for x in sys.argv[1].split(',')]:
    d=bytearray(base); assert d[0x26C5F0:0x26C5F2]==b'\x0c\x21'; d[0x26C5F0]=f
    p='/tmp/fixfa/ft%d.gba'%f; open(p,'wb').write(d)
    fa.ROMS['jp']=p
    g=G('jp','team'); g.run(300)
    ram=g.rd(0x2020000,0x30000)
    for m in re.finditer(re.escape(enc("ミュウツー")+b"\xff"),ram):
        a=0x2020000+m.start()
        for i,b in enumerate(enc('アイウエオカキクケコ')): g.w8(a+i,b)
    g.keys('S D A w60 A w30 A w200'); fs.append(g.sh('ft%d'%f)); g.close()
big(fs,'/tmp/fixfa/_ft.png',2,2)
