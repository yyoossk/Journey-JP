from f import *
m=M('dn3',('jp','e5'),'dn'); reenter(m)
m.keys('S W60 D W30 D W30 D W30 D W30 A W120 .')
for k in 'R . R . R . A W200 . A W200 . E . D . D . B .'.split(' '):
    m.keys(k)
m.flush('dn',2)
