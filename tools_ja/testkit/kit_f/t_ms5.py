from k import *
m = M('home', ('jp',), 'ms5')
m.setflag(0x82C)
m.warp(44, 9, 6, 14, wait=200)
m.keys('HU8 W30 . HU3 W20 . A W60 . A W60 . A W60 .')
m.setflag(0x102); m.setflag(0x140); m.setflag(0x101 + 150)
m.keys('A W60 . A W60 . A W60 . D W20 . A W60 . A W60 . A W60 . A W60 .')
print('title', m.getvar('jp', 0x40D2))
m.flush('ms5', 4)
