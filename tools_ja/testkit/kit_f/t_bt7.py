from k import *
m = M('bt_lobby', ('jp',), 'bt7')
print(F.objs_live(m, 'jp'), m.loc())
L = F.layout(m, 'jp'); w, h, M2 = L
for y in range(0, 17):
    print('%2d ' % y + ''.join(('#' if (M2[(y + 7) * w + x + 7] & 0x0C00) else '.') for x in range(0, 19)))
m.keys('HL3 W20 . A W60 . A W60 .')
m.warp(31, 0, 3, 13, wait=120); m.keys('HU3 W20 . A W60 . A W60 . A W60 .')
m.flush('bt7', 4)
