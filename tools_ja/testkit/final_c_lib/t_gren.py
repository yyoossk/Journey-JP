from f import *
import sys
v=sys.argv[1]
m=M('home2',(v,),'gren')
setteam(m,[(0x458,[58,94,57,19],0),(129,[150,0,0,0],0)]); m.keys('W60')
# double wild so battle continues after first KO
wild(m,18,60,0,20,60,0); m.run(300)
g=m.G[v]
fs=battle_loop(m,v,'gren_'+v,maxp=120,every=1)
sheet([[f] for f in fs],SH+'/gren_%s.png'%v,cols=6)
print(len(fs))
