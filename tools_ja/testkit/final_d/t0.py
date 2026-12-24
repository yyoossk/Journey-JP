from f import *
m=M('home',('jp','e5'),'t0')
for t in m.vers: print(t, hex(m.cb2(t)), m.in_ow(t), m.loc()[t], party_info(m,t) if t=='jp' else '')
m.warp(37,2,10,10)
m.keys('B .')
print(m.loc())
for t in m.vers: print(t, hex(m.cb2(t)), m.in_ow(t))
m.flush('t0')
