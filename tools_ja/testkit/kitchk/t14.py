from k import *
for st,dirk in [('home','right'),('map_ss10','down'),('sf0','down'),('map_pew40_0','down')]:
    res=[]
    for hold in [None,'b']:
        m=F.M(st,('e5',),'t14'); m.run(30); g=m.G['e5']
        p0=m.pos('e5')
        if hold: g.hold(hold)
        # gbah hold may take only one key; try combined
        try:
            g.hold((hold+','+dirk) if hold else dirk)
        except Exception as e:
            g.hold(dirk)
        m.run(48); g.hold('none'); m.run(20)
        p1=m.pos('e5'); res.append((hold,p0,p1)); m.close()
    print(st,res)
