from f import *
m=M('eg6',('jp','e5'),'eg7')
done={t:False for t in m.vers}
for t,g in m.G.items():
    for i in range(80):
        d='left' if i%2 else 'right'
        g.hold(d); g.run(64); g.hold('none'); g.run(4)
        if not m.in_ow(t):
            done[t]=i; break
print(done)
m.run(60)
for i in range(16): m.keys('W120 . A W30')
m.flush('eg7',2)
m.save('eg7')
