from f import *
m=M('map_saf48_2',('jp','e5'),'dojo')
ev=map_events(m,'jp')['objs'][0]; print(ev)
m.warp(48,2,ev['x'],ev['y']+1,wait=150)
for t,g in m.G.items(): g.press('up',3,10); g.run(20)
for k in 'A A A A A A A A'.split(): m.keys('A W70 .')
for k in 'A . D . A . A . U . A . D . D . A . D . A . A .'.split():
    m.keys(k if k=='.' else k+' W50')
m.flush('dojo',2)
