from k import *
fs=[]
for st in ['eg7','sf0','dn0']:
    try:
        m=F.M(st,('e5',),'t6'+st); m.run(60)
        fs+=m.keys('. B W30 B W30 S W40 D W20 A W90 . A W40 A W90 R W40 .')
        m.keys('D W40 .')
        fs+=m.keys('D W40 .')
    except Exception as e: print(st,e)
sheet([x[0] for x in fs],'/tmp/kitchk/t6.png',4)
