from f import *
m=M('se0',('jp','e5'),'box')
m.keys('S W60 D W30 A W90 Rb W120 .')
for k in 'A A . D . D . D . D . B . U U U U U . A .'.split():
    m.keys(k if k=='.' else k+' W50')
m.save('box1')
m.flush('box',2)
