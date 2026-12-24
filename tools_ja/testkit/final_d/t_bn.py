from f import *
m=M('home',('jp','e5'),'bn')
m.keys('B S W60 D W30 A W90 Rb W150 .')
for k in 'U U U U . A . D . D . A . B . B . S . B . E . B .'.split():
    m.keys(k if k=='.' else k+' W60')
m.flush('bn',2)
