from f import *
m=M('home',('jp','e5'),'eg0')
m.warp(59,0,-1,-1,wait=300,wid=0); m.keys('B B .')
for t in m.vers: print(t,m.loc()[t],map_events(m,t)['objs'],map_events(m,t)['warps'])
m.flush('eg0')
