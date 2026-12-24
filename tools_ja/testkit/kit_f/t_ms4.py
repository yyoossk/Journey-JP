from k import *
m = M('home', ('jp',), 'ms4')
m.setflag(0x82C)
m.warp(44, 9, 6, 13, wait=200)
print(F.objs_live(m, 'jp'), m.loc())
print([ (o['x'],o['y'],hex(o['script']),o['gfx']) for o in F.map_events(m,'jp')['objs']])
L = F.layout(m, 'jp'); w, h, M2 = L
for y in range(0, h - 14):
    print('%2d ' % y + ''.join(('#' if (M2[(y + 7) * w + x + 7] & 0x0C00) else '.') for x in range(0, w - 14)))
