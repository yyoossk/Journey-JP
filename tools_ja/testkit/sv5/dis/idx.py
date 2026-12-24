import re,pickle,bisect,sys
v=sys.argv[1]
L=open(v+'.s').read().split('\n')
addr=[];ins=[]
for l in L:
    m=re.match(r'\s*([0-9a-f]+):\s+([0-9a-f]{4}(?: [0-9a-f]{4})?)\s+(.*)',l)
    if m: addr.append(int(m.group(1),16)); ins.append(m.group(3).split('@')[0].strip())
starts=[a for a,i in zip(addr,ins) if re.match(r'push\s+\{.*lr\}',i)]
calls={}
for a,i in zip(addr,ins):
    m=re.match(r'bl\s+0x([0-9a-f]+)',i)
    if m: calls.setdefault(int(m.group(1),16),[]).append(a)
pickle.dump((addr,ins,starts,calls),open(v+'.pkl','wb'))
print(len(addr),len(starts),len(calls))
