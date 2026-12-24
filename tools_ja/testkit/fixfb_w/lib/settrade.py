import sys; sys.path.insert(0,'/tmp/fixfb_w/lib'); from j import *; from team import make, PARTY
st,out,sp=sys.argv[1],sys.argv[2],int(sys.argv[3])
j=J(st); base=j.rd(PARTY,100)
b=make(0,sp,[33,0,0,0],base,ROMD)
for i,c in enumerate(b): j.g.w8(PARTY+i,c)
print(j.g.call(0x081EDDF1,PARTY)); j.run(5); j.save(out)
