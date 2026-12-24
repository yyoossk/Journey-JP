import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
from PIL import Image
rom,st,flag,tag=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4]
g=GBA(rom); g.load_state(st)
sb1=g.r32(0x030054DC)
v=g.r8(sb1+0x130D); g.w8(sb1+0x130D,(v|0x80) if flag=='on' else (v&0x7f))
BM=0x02002D4C
keys=['a','up','a','left','a','down','a','right']
inb=False
for i in range(300):
    if g.r16(BM) and g.r32(0x02002924) and g.r16(BM+0x2E):
        inb=True; break
    k=keys[i%8]
    if k=='a': g.press('a',6,20)
    else: g.hold(k); g.run(20); g.hold('none')
    g.run(10)
g.run(400)
def info():
    out=[]
    for b in range(4):
        o=BM+0x8C*b
        if g.r16(o): out.append((hex(g.r16(o)),[g.r8(o+0x22+i) for i in range(3)],[g.r16(o+0xC+2*i) for i in range(2)]))
    return out
print(tag,'inbattle',inb,'flags',hex(g.r32(0x02002924)),info())
shots=[]
for k in range(10):
    g.press('a',6,30); g.run(60); f='s/%s_%d.png'%(tag,k); g.shot(f); shots.append(f)
print(tag,'after',info(),'pc',hex(g.pc()))
im=Image.new('RGB',(240*5,320))
for i,f in enumerate(shots): im.paste(Image.open(f),(240*(i%5),160*(i//5)))
im.save('s/%s_grid.png'%tag)
