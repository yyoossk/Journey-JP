import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
from PIL import Image
T=0x3006F78; which=[int(x) for x in sys.argv[1].split(',')]
g=GBA('/tmp/eng.gba'); g.load_state('/tmp/engl/fb/_h1.ss')
g.run(10)
for i in which: g.w16(T+40*i+8+18,1919)
fs=[]
for k in range(10):
    g.run(30 if k<5 else 60); f='/tmp/engl/fw6_%d.png'%k; g.shot(f); fs.append(f)
    print(k,hex(g.r32(T+160)),g.r16(T+168))
    if k==5: g.hold('none')
g.close()
ims=[Image.open(f) for f in fs]; W,H=ims[0].size
c=Image.new('RGB',(W*5,H*2))
for i,im in enumerate(ims): c.paste(im,((i%5)*W,(i//5)*H))
c.save('/tmp/engl/fish_sheet4.png')
