import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
for seq in ([12],[11,12],list(range(1,12)),list(range(1,13))):
    g=G(sys.argv[1],sys.argv[2]); bad=None
    for k,i in enumerate(seq):
        run_script(g,b'\x44'+struct.pack('<HH',i,3),2)
        if g.r32(0x3006a1c)!=0x81c8ddd: bad=(k,i); break
    print(seq,bad); g.close()
