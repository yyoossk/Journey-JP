import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
from PIL import Image
g=GBA(sys.argv[1]); g.load_state('/tmp/bb/editor.ss')
shots=[]
def s():
    f='s/t12_%02d.png'%len(shots); g.shot(f); shots.append(f)
s()
for k in sys.argv[2].split(','):
    g.press(k,6,20); g.run(40); s()
im=Image.new('RGB',(240*4,160*((len(shots)+3)//4)))
for i,f in enumerate(shots): im.paste(Image.open(f),(240*(i%4),160*(i//4)))
im.save('s/t12.png')
