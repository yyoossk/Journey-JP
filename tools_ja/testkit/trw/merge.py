import sys
def parse(p):
    d={};order=[]
    t=open(p,encoding='utf-8').read().split('\n')
    i=0
    while i<len(t):
        if t[i].startswith('@@ '):
            k=t[i][3:].strip();order.append(k);d[k]=t[i+1] if i+1<len(t) else '';i+=2
        else:i+=1
    return d,order
name,new=sys.argv[1],sys.argv[2]
s,o=parse(f'/home/claude/Journey-JP/tr/src/{name}.txt')
try: j,_=parse(f'/home/claude/Journey-JP/tr/ja/{name}.txt')
except FileNotFoundError: j={}
n,_=parse(new)
out=[];miss=[]
for k in o:
    if k in j and j[k].strip(): v=j[k]
    elif k in n: v=n[k]
    else: miss.append(k); continue
    out.append(f'@@ {k}\n{v}\n')
extra=[k for k in n if k not in s]
open(f'/home/claude/Journey-JP/tr/ja/{name}.txt','w',encoding='utf-8').write('\n'.join(out))
print('missing',miss,'extra',extra,'total',len(out),'/',len(o))
