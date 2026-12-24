import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
for st in ('team2','gv50','gv55','gv56'):
    g=G('jp',st); g.watch(0x2000000,0x2040000); g.run(3); g.wlog('/tmp/final_a/wx.log')
    n=sum(1 for _ in open('/tmp/final_a/wx.log')); print(st,n, hex(g.pc())); g.close()
