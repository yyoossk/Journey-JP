from k import *
m = M('bt_lobby', ('jp',), 'bt8')
m.setvar(0x40C9, 30); m.setvar(0x40C7, 5); m.setvar(0x40CC, 12); m.setvar(0x40C8, 3)
m.warp(31, 0, 2, 13, wait=150); m.keys('HU2 W30 . A W60 . A W60 . A W60 . A W60 .')
m.flush('bt8', 5)
