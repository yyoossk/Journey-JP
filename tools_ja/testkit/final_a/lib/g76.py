import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *; from team import *
d=team_bytes()
for v,st in (('e4','ng8'),('jp','intro3')):
    g=G(v,st); give(g,0x2036130,0x203611c,d); g.run(900); g.st('tm4')
    bad=None
    for k,i in enumerate(range(1,30)):
        run_script(g,b'\x44'+struct.pack('<HH',i,3),2)
        if g.r32(0x3006a1c)!=0x81c8ddd: bad=(k,i); break
    print(v,bad); g.close()
