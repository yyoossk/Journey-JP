import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
from PIL import Image
g=GBA(sys.argv[1]); g.load_state('/tmp/bb/menu.ss')
shots=[]
def s():
    f='s/t10_%02d.png'%len(shots); g.shot(f); shots.append(f)
g.press('down',6,20); g.run(10); g.press('a',6,30); g.run(90); s()
g.press('a',6,30); g.run(40); s()
g.save_state('/tmp/bb/party_sub.ss')
im=Image.new('RGB',(240*4,160*((len(shots)+3)//4)))
for i,f in enumerate(shots): im.paste(Image.open(f),(240*(i%4),160*(i//4)))
im.save('s/t10.png')
