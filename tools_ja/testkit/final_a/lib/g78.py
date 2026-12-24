import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
g=G('jp','b11')
g.watch(0x3006A18,0x3006A20)
run_script(g,b'\x44'+struct.pack('<HH',12,3),2)
g.wlog('/tmp/final_a/wm.log'); print(hex(g.r32(0x3006a1c)))
