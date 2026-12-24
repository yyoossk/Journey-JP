import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
g=G('jp','gv50')
for it in range(51,56): run_script(g,b'\x44'+struct.pack('<HH',it,3),3)
g.st('gv55')
g.watch(0x2000000,0x2040000)
run_script(g,b'\x44'+struct.pack('<HH',56,3),3)
g.wlog('/tmp/final_a/w56.log')
sb=g.r32(0x30054dc); print('sb1',hex(sb))
