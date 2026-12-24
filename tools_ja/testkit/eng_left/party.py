import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
from PIL import Image
FAKE=0x0203FF00; fs=[]
for sid,win in ((12,0),(12,1),(11,1),(12,2)):
    g=GBA('/tmp/eng.gba'); g.load_state('/tmp/fdx/ss/bag0_jp.ss'); g.run(20)
    g.press('start'); g.run(30); g.press('down'); g.run(20); g.press('a'); g.run(150)
    for i in range(16): g.w8(FAKE+i,0)
    g.w8(FAKE+4,win)
    g.call(0x082A650D, win, 0x11)
    g.call(0x08256851, sid, FAKE, 0)
    g.call(0x082A60B5, win, 3); g.run(5)
    f='/tmp/engl/party_%d_%d.png'%(sid,win); g.shot(f); fs.append(f); g.close()
ims=[Image.open(f) for f in fs]; W,H=ims[0].size
c=Image.new('RGB',(W*4,H))
for i,im in enumerate(ims): c.paste(im,(i*W,0))
c.resize((W*8,H*2)).save('/tmp/engl/party.png')
