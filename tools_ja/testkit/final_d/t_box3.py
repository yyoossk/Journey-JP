from f import *
m=M('se0',('jp','e5'),'box3')
m.keys('S W60 D W30 A W90 Rb W150')
m.keys('L W50 A W50 D W40 D W40 A W90 . A W60 . B W60 . B W60 A W60 . B W90 B W90 .')
m.keys('A W60 D W30 D W30 D W30 D W30 A W90 .')
for k in 'Rb . Rb . Lb . Lb . D . D . D . D . D . D . D . D . A .'.split():
    m.keys(k if k=='.' else k+' W50')
m.save('box3')
m.flush('box3',2)
