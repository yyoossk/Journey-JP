from f import *
m=M('box3',('jp','e5'),'box4')
m.keys('B W60 B W60 B W60 B W60 B W60')
m.keys('S W60 A W90 U W30 U W30 U W30 U W30 U W30 A W60 U W30 U W30 . A W90 .')
for k in 'Rb . Rb . Rb . Rb . Rb . Rb . Lb .'.split():
    m.keys(k if k=='.' else k+' W50')
m.flush('box4',2)
