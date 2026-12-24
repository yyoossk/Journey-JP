from f import *
m=M('eg2',('jp','e5'),'eg3')
for t,g in m.G.items():
    s1=m.sb1(t); g.w32(s1+0x313C,0x0000A5A5|0x8000)
m.warp(37,34,-1,-1,wid=0,wait=300); m.keys('B .')
for t in m.vers:
    print(t,m.loc()[t],[(o['lid'],o['gfx'],o['x'],o['y']) for o in objs_live(m,t)])
m.save('eg3')
m.flush('eg3')
