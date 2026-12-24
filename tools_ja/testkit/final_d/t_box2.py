from f import *
m=M('se0',('jp','e5'),'box2')
m.keys('S W60 D W30 A W90 Rb W150')
for k in 'L . A . D . D . D . D . D . D .'.split():
    m.keys(k if k=='.' else k+' W50')
m.save('box2')
m.flush('box2',2)
