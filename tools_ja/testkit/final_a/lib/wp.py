import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
st,new,grp,num=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
wid=int(sys.argv[5]) if len(sys.argv)>5 else 0
x=int(sys.argv[6]) if len(sys.argv)>6 else 0; y=int(sys.argv[7]) if len(sys.argv)>7 else 0
g=G('jp',st)
run_script(g,bytes([0x39,grp,num,wid])+struct.pack('<hh',x,y),3)
g.run(300); g.sh(new); g.st(new)
sb=g.r32(0x30054dc); print(new,g.rd(sb,6).hex())
