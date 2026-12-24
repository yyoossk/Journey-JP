from k import *
m = M('home', ('base',), 'verm')
m.warp(37, 5, 38, 44, wait=250)
m.keys('.')
L = F.layout(m, 'base')
w, h, M2 = L
for y in range(38, 50):
    print('%2d ' % y + ''.join(('#' if (M2[(y + 7) * w + x + 7] & 0x0C00) else '.') for x in range(28, 52)))
print([ (o['x'],o['y']) for o in F.objs_live(m,'base')])
m.flush('verm', 1)
