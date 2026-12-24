from f import *
m=M('home',('jp',),'pc0')
m.warp(39,4,-1,-1,wid=0,wait=300); m.keys('B .')
e=map_events(m,'jp'); print(m.loc(), e['bgs'], [(o['x'],o['y'],o['gfx']) for o in e['objs']])
m.flush('pc0')
