import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from f import *
import sys
vers=tuple(sys.argv[1].split(','))
m=M('home2',vers,'bt3')
team=[(150,[540,396,58,105],305),(0x458,[57,94,58,19],0),(384,[620,245,89,349],0)]
setteam(m,team); m.keys('W60')
wild(m,18,60); m.run(400)
def until_menu(t,g,maxn=30):
    for i in range(maxn):
        f=f'{JJP_SCR}/final_c/_um_%s.png'%t; g.shot(f)
        im=Image.open(f).crop((100,112,240,160)); 
        # menu shown: right part colorful; detect by many distinct colors? fall back: press nothing, wait
        g.run(40)
for k in range(8): m.keys('W60 .')
m.keys('A W60 .'); m.keys('S W30 .'); m.keys('A W200 .')
for i in range(10): m.keys('W80 .')
m.save('bt3')
m.flush('bt3_'+'_'.join(vers),2)
