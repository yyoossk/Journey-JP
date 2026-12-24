import sys,hashlib; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *
v=sys.argv[1]; st=sys.argv[2]; g=G(v,st)
if len(sys.argv)>4: g.keys(sys.argv[4])
for pk in range(int(sys.argv[3])):
    seen=[]
    for i in range(240):
        f=g.sh('bag%d_%03d'%(pk,i))
        h=hashlib.md5(open(f,'rb').read()).hexdigest()
        if h in seen[-2:]: break
        seen.append(h)
        g.pk('down',1,14)
    print(pk,i,flush=True)
    g.pk('right',1,40)
