import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
from PIL import Image
g=GBA(sys.argv[1]); g.load_state('/tmp/play104_c/ss/after_lance.jp.ss'); g.run(30)
j=g.r32(0x03000AD8); print('175',hex(g.r8(j+0x175)))
g.w8(j+0x175,g.r8(j+0x175)|2)
shots=[]
def s():
    f='s/t9_%02d.png'%len(shots); g.shot(f); shots.append(f)
s()
g.press('start',6,30); g.run(30); s()
open('/tmp/bb/_ok','w')
im=Image.new('RGB',(240*4,160*((len(shots)+3)//4)))
for i,f in enumerate(shots): im.paste(Image.open(f),(240*(i%4),160*(i//4)))
im.save('s/t9.png'); g.save_state('/tmp/bb/menu.ss')
