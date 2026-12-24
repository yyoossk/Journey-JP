import sys,re
def parse(p):
    d={};order=[];cur=None
    for line in open(p,encoding='utf-8'):
        line=line.rstrip('\n')
        if line.startswith('@@ '):
            cur=line[3:].strip();order.append(cur);d[cur]=None
        elif cur is not None and d[cur] is None and line!='':
            d[cur]=line
    return order,d
so,sd=parse(sys.argv[1])
try: jo,jd=parse(sys.argv[2])
except FileNotFoundError: jd={}
for k in so:
    if jd.get(k) is None: print('@@',k,'\n'+(sd[k] or ''))
