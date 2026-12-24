from f import *
m=M('quest1',('jp','e5'),'q'); reenter(m)
m.keys('S W60 E W90 .')
for k in 'A W60 . D W40 . D W40 . A W60 . B W40 . R W40 . R W40 . R W40 . L W40 . B W60 .'.split(' '): m.keys(k)
m.flush('q',cols=2)
