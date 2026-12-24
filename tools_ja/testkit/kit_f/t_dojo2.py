from k import *
m = M('map_saf48_2', ('base',), 'dojo2')
ev = F.map_events(m, 'base')['objs'][0]
m.warp(48, 2, ev['x'], ev['y'] + 1, wait=150)
g = m.G['base']; g.press('up', 3, 10); g.run(20)
m.keys('A W60 A W60 A W60 A W60 A W60')
m.keys('A W80 A W80 A W80')          # mewtwo さんか
m.keys('D W20 A W40 A W40 D W20 A W40 A W40 .')
m.keys('S W60 . A W60 . A W80 . A W80 .')
m.save('dojo_pre')
for i in range(8):
    m.keys('W60 .')
    open('/tmp/kitf/dojo_struct%d.bin' % i, 'wb').write(m.rd('base', DOJO, 0x1AC))
m.flush('dojo2', 4)
