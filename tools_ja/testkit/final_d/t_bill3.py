from f import *
m=M('bill2',('jp','e5'),'bill3')
m.keys('B W30 B W30')
def step(d,n):
    for i in range(n):
        for g in m.G.values(): g.press(d,8,10); g.run(16)
step('left',1); step('up',2); m.keys('.')
print({t:m.pos(t) for t in m.vers})
for i in range(30): m.keys('A W80 .')
m.save('bill3')
m.flush('bill3',2)
