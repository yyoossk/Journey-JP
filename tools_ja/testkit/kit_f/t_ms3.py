# 殿堂入り まえは かくれる・しょうごうの 人・あんないの 子
from k import *
m = M('home', ('jp',), 'ms3')
m.warp(37, 1, 7, 31, wait=200)
print('before champion objs', [(o['x'], o['y']) for o in F.objs_live(m, 'jp')], 'hide', m.getflag('jp', 0x368))
m.setflag(0x82C)
m.warp(37, 0, 10, 8, wait=200)
print('pallet objs', [(o['x'], o['y']) for o in F.objs_live(m, 'jp')], 'hide', m.getflag('jp', 0x368))
m.keys('HU3 W20 A W60 . A W60 . A W60 . A W60 . A W60 . A W60 . A W60 .')
m.warp(44, 9, 6, 13, wait=200)
m.keys('HU3 W20 A W60 . A W60 . A W60 .')
for f in (0x140, 0x102, 0x105, 0x154 - 1):
    pass
m.setflag(0x102); m.setflag(0x140); m.setflag(0x101 + 150)
m.keys('A W60 . A W60 . A W60 . D W20 . A W60 . A W60 . A W60 .')
print('title', m.getvar('jp', 0x40D2))
m.keys('A W60 . A W60 . A W60 .')
m.flush('ms3', 4)
