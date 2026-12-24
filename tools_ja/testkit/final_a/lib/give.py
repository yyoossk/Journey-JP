import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
g=G('jp','team2')
run_script(g,b''.join(b'\x44'+struct.pack('<HH',i,3) for i in range(1,790)),20)
g.run(60000); g.st('itA'); 
run_script(g,b''.join(b'\x44'+struct.pack('<HH',i,3) for i in range(790,1011)),20)
g.run(20000); g.st('items1'); print(hex(g.r32(0x3006a1c)))
g.pk('b',1,30); g.pk('start',1,80); g.pk('down',2,30); g.pk('a',1,150); g.st('items0'); g.sh('it0')
