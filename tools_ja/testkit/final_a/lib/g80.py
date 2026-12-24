import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
g=G('jp','b11')
g.watch(0x40000B0,0x40000E0)
run_script(g,b'\x44'+struct.pack('<HH',12,3),0)
g.run(1)
g.wlog('/tmp/final_a/wd.log')
