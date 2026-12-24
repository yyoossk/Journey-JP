import json,re,sys
sys.path.insert(0,'/tmp/trw')
def nk(s):
    s=s.lower().replace('’',"'").replace('é','e')
    return re.sub(r'\\[nlp]|\s|\{[^}]*\}|\$','',s)
M=json.load(open('/tmp/trw/bt.json'))
K={nk(e):(e,j) for e,j in M.items()}
def parse(p):
    d={};order=[];cur=None
    for line in open(p,encoding='utf-8'):
        line=line.rstrip('\n')
        if line.startswith('@@ '):
            cur=line[3:].strip();order.append(cur);d[cur]=None
        elif cur is not None and d[cur] is None and line!='':
            d[cur]=line
    return order,d
so,sd=parse(sys.argv[1]); _,jd=parse(sys.argv[2])
hit=miss=0
for k in so:
    if jd.get(k): continue
    h=K.get(nk(sd[k]))
    if h: hit+=1; print('@@',k,'\n#',sd[k],'\n'+h[1]+'\n')
    else: miss+=1
print(hit,miss,file=sys.stderr)
