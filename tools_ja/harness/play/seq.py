import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
from PIL import Image
import glob,os
for _f in glob.glob('/tmp/s/q*.png'): os.remove(_f)
g=GBA('/home/claude/Journey-JP/work/journey_jp.gba'); g.load_state(sys.argv[1])
g.hold('none')
shots=[]
for step in sys.argv[2].split():
    k,n=(step.split('*')+['1'])[:2]
    for _ in range(int(n)):
        if k=='W': g.run(int(sys.argv[4]) if len(sys.argv)>4 else 40)
        else: g.press(k,6,30); g.run(20)
        f='/tmp/s/q%02d.png'%len(shots); g.shot(f); shots.append(f)
if len(sys.argv)>3 and sys.argv[3]!='-': g.save_state(sys.argv[3])
cols=4
im=Image.new('RGB',(240*cols,160*((len(shots)+cols-1)//cols)))
for i,f in enumerate(shots): im.paste(Image.open(f),(240*(i%cols),160*(i//cols)))
im.save('/tmp/s/seq.png')
