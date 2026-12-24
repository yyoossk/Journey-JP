import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
from PIL import Image
g=GBA(sys.argv[1]); g.load_state(sys.argv[2])
m={'U':'up','D':'down','L':'left','R':'right'}
shots=[]
for st in sys.argv[4].split():
    k=st[0]; n=int(st[1:] or 1)
    if k in m: g.hold(m[k]); g.run(n); g.hold('none'); g.run(30)
    elif k=='W': g.run(n)
    else:
        for _ in range(n): g.press({'A':'a','B':'b','S':'start','E':'select'}[k],6,24); g.run(20)
    f='/tmp/jw/t/_w%02d.png'%len(shots); g.shot(f); shots.append(f)
g.save_state(sys.argv[3]+'.ss')
cols=6
im=Image.new('RGB',(240*cols,160*((len(shots)+cols-1)//cols)))
for i,f in enumerate(shots): im.paste(Image.open(f),(240*(i%cols),160*(i//cols)))
im=im.resize((im.width//2*1, im.height//2*1))
im.save(sys.argv[3]+'.png')
