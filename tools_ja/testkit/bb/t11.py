import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
from PIL import Image
g=GBA(sys.argv[1]); g.load_state('/tmp/bb/party_sub.ss') if len(sys.argv)<3 or sys.argv[2]!='E' else None
shots=[]
def s():
    f='s/t11_%02d.png'%len(shots); g.shot(f); shots.append(f)
for i in range(4): g.press('down',6,14); g.run(6)
g.press('a',6,30); g.run(120); s()
g.save_state('/tmp/bb/editor.ss')
for k in sys.argv[2:]:
    g.press(k,6,20); g.run(40); s()
im=Image.new('RGB',(240*4,160*((len(shots)+3)//4)))
for i,f in enumerate(shots): im.paste(Image.open(f),(240*(i%4),160*(i//4)))
im.save('s/t11.png')
