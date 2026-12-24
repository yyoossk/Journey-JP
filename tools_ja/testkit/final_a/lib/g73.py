import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
for seq in ([11],[10],[5,6,7,8,9,10,11],[1,2,3,4,5,6,7,8,9,10],[12,13,14,15,16,17,18,19,20,21,22],[1]*15):
    g=G('jp','intro3'); bad=None
    for k,i in enumerate(seq):
        run_script(g,b'\x44'+struct.pack('<HH',i,3),3)
        if g.r32(0x3006a1c)!=0x81c8ddd: bad=(k,i); break
    print(seq,bad); g.close()
