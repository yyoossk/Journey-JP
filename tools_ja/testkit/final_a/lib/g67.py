import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
for st in ('team2','gv50','gv56'):
    g=G('jp',st); run_script(g,b'',5)
    print(st,'noop',hex(g.r32(0x3006a1c))); g.close()
    g=G('jp',st); g.run(30); g.pk('start',1,60); g.sh('st_'+st); print(st,'start',hex(g.r32(0x3006a1c))); g.close()
