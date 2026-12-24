import sys,re,bisect;sys.path.insert(0,'/tmp/sv5/dis');from lib import *
d=V4()
sites=[i for i,ins in enumerate(d.ins) if ins.startswith('ldr') and 'pc,' in ins and d.lit(i)==0x30054E0]
for i in sites:
    rS=d.ins[i].split()[1].rstrip(',')
    out=[]
    for j in range(i+1,i+40):
        ins=d.ins[j]
        m=re.match(r'ldr\s+(r\d+), \[%s(?:, #0x0)?\]$'%rS,ins)
        if m:
            rB=m.group(1); out.append(('%x'%d.addr[j],ins))
            for k in range(j+1,j+14):
                if re.search(r'\b%s\b'%rB,d.ins[k]): out.append(('%x'%d.addr[k],d.ins[k]))
            break
    print('== site %x func %x: %s'%(d.addr[i],d.func(d.addr[i]),' | '.join(a+' '+b.replace('\t',' ') for a,b in out[:6])))
