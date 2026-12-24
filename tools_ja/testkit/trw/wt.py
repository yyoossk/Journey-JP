import sys, struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/testkit/final_h')
from f import *
m=M('se0',('jp',),'trw2'); reenter(m)
m.keys('S W60 D W30 A W90 A W60 D W30 D W30 D W30 D W30 A W90')
g=m.G['jp']
g.watch(0x2039ff0, 0x2039ff0+64*0x44)
m.keys('D W40')
g.wlog('/tmp/trw/wl.txt')
