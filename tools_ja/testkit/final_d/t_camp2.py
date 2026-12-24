from f import *
m=M('camp0',('jp',),'camp2')
m.run(1500); m.keys('.')
for t,g in m.G.items(): g.press('up',3,10); g.run(20)
print(m.loc(), m.pos('jp'))
m.keys('A W60 . A W60 . A W60 . A W60 . A W60 .')
m.save('camp1')
m.flush('camp2',cols=3)
