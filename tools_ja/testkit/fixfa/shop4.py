import sys; sys.path.insert(0,'/tmp/fixfa'); from fa import *
fs=[]
for on in (0,1):
    g=G('jp','shop'); g.run(5)
    p=g.r32(0x3000AD8); print(hex(g.r32(p+0x16C)), hex(g.r8(p+0x175)))
    if on: g.w8(p+0x175, g.r8(p+0x175)|1)
    g.keys('A w60 A w60 A w120'); fs.append(g.sh('s4_%d'%on))
    g.hold('down'); g.run(200); g.hold('none'); g.run(30); fs.append(g.sh('s4b_%d'%on))
    g.close()
big(fs,'/tmp/fixfa/_s4.png',2,1)
