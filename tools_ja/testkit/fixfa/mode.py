import sys,struct; sys.path.insert(0,'/tmp/fixfa'); from fa import *
for v,st in (('jp','team'),('en','team'),('en','t105'),('en','o105')):
    g=G(v,st); g.run(60)
    ram=g.rd(0x2000000,0x40000)
    k=ram.find(struct.pack('<I',0x314E524A))
    out=[]
    while k>=0:
        out.append((hex(0x2000000+k),ram[k-4:k+12].hex())); k=ram.find(struct.pack('<I',0x314E524A),k+1)
    print(v,st,out[:6]); g.close()
