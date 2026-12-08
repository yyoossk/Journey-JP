import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
from PIL import Image
g=GBA('/home/claude/Journey-JP/work/journey_jp.gba'); g.load_state(sys.argv[1])
shots=[]
# steps: "U60 A B30 ..." direction letter+frames hold, A/B press
for st in sys.argv[2].split():
    k=st[0]; n=int(st[1:] or 1)
    m={'U':'up','D':'down','L':'left','R':'right'}
    if k in m:
        g.hold(m[k]); g.run(n); g.hold('none'); g.run(10)
    elif k=='W': g.run(n)
    else:
        for _ in range(n): g.press({'A':'a','B':'b','S':'start'}[k],6,30); g.run(20)
    f='/tmp/s/w%02d.png'%len(shots); g.shot(f); shots.append(f)
if sys.argv[3]!='-': g.save_state(sys.argv[3])
cols=4
im=Image.new('RGB',(240*cols,160*((len(shots)+cols-1)//cols)))
for i,f in enumerate(shots): im.paste(Image.open(f),(240*(i%cols),160*(i//cols)))
im.save('/tmp/s/walk.png')
