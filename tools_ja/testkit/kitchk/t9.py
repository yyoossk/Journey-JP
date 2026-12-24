from k import *
fs=[]
for st in ['map_d81','map_ss10']:
    m=F.M(st,('e5',),'t9'+st); m.run(1500)
    fs+=m.keys('. S W40 . D W20 D W20 D W20 A W120 . A W120 . B W60 .')
sheet([x[0] for x in fs],'/tmp/kitchk/t9.png',5)
