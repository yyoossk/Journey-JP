from f import *
import sys
vers=tuple(sys.argv[1].split(','))
m=M('home2',vers,'bt3')
team=[(150,[540,396,58,105],305),(0x458,[57,94,58,19],0),(384,[620,245,89,349],0)]
setteam(m,team); m.keys('W60')
wild(m,18,60); m.run(400)
def until_menu(t,g,maxn=30):
    for i in range(maxn):
        f='/tmp/final_c/_um_%s.png'%t; g.shot(f)
        im=Image.open(f).crop((100,112,240,160)); 
        # menu shown: right part colorful; detect by many distinct colors? fall back: press nothing, wait
        g.run(40)
for k in range(8): m.keys('W60 .')
m.keys('A W60 .'); m.keys('S W30 .'); m.keys('A W200 .')
for i in range(10): m.keys('W80 .')
m.save('bt3')
m.flush('bt3_'+'_'.join(vers),2)
