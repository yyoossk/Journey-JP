from f import *
m=M('map_bill62_0',('jp','e5'),'bill2')
m.warp(62,0,10,7,wait=120)
for t,g in m.G.items(): g.press('up',3,10); g.run(20)
for i in range(10): m.keys('A W70')
m.run(600); m.keys('.')
for t,g in m.G.items():
    print(t,m.pos(t),[ (o['x'],o['y']) for o in objs_live(m,t)], m.getvar(t,0x4050) if False else '')
def step(d,n):
    for i in range(n):
        for g in m.G.values(): g.press(d,8,10); g.run(16)
step('left',6); step('up',1); m.keys('.')
print({t:m.pos(t) for t in m.vers})
for i in range(24): m.keys('A W80 .')
m.save('bill2')
m.flush('bill2',2)
