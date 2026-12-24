import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
from PIL import Image
g=GBA('/home/claude/Journey-JP/work/journey_jp.gba',sav='/tmp/kitchk/sav/t13.sav')
fs=[]
for i in range(8):
    g.run(300); f='/tmp/kitchk/shots/t13_%d.png'%i; g.shot(f); fs.append(f)
    if i==3: g.press('start')
ims=[Image.open(f).convert('RGB') for f in fs]
M=Image.new('RGB',(240*4,160*2))
for i,im in enumerate(ims): M.paste(im,((i%4)*240,(i//4)*160))
M.save('/tmp/kitchk/t13.png'); g.close()
