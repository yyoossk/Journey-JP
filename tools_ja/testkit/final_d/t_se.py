from f import *
m=M('ng5',('jp','e5'),'se')
print({t:party_info(m,t) for t in ('jp',)}, {t:m.G[t].r8(V[t]['count']) for t in m.vers})
setteam(m)
m.save('se0')
m.keys('S W60 D W30 A W90 . A W60 .')
for k in 'D D D D D D'.split(): m.keys(k+' W30 .')
m.flush('se',2)
