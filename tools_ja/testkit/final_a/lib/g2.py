import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
g=G('jp','team2')
for i in range(1,40):
    run_script(g,b'\x44'+struct.pack('<HH',i,3),10)
g.pk('start',1,60); g.pk('down',2,30); g.pk('a',1,120); g.pk('right',2,40); g.sh('g2a')
for i in range(6): g.pk('up',1,14)
g.sh('g2b')
