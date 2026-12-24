import sys,struct; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
from PIL import Image
T=0x3006F78
shots=[]
def run(mode,out):
    g=GBA('/tmp/eng.gba'); g.load_state('/tmp/engl/fb/_h.ss'); g.hold('a'); g.run(70); g.hold('none')
    if mode=='win':
        for i in (4,5): g.w16(T+40*i+8+18,1919)
        g.hold('a'); g.run(10); g.hold('none')
        for k in range(5): g.run(45); f='/tmp/engl/%s_%d.png'%(out,k); g.shot(f); shots.append(f)
    else:
        for k in range(4):
            g.press('b',4,10); g.run(40); f='/tmp/engl/%s_%d.png'%(out,k); g.shot(f); shots.append(f)
    g.close()
run('win','fw'); run('b','fb')
ims=[Image.open(f) for f in shots]; W,H=ims[0].size
c=Image.new('RGB',(W*5,H*2))
for i,im in enumerate(ims): c.paste(im,((i%5)*W,(i//5)*H))
c.save('/tmp/engl/fish_sheet.png')
