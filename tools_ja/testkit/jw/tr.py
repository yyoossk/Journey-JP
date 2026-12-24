import sys,re
def parse(p):
    out=[];cur=None
    try: lines=open(p,encoding='utf-8').read().split('\n')
    except FileNotFoundError: return []
    for l in lines:
        if l.startswith('@@ '):
            cur=l[3:].strip(); out.append([cur,None])
        elif cur is not None and out[-1][1] is None and l!='':
            out[-1][1]=l
    return out
cmd=sys.argv[1]
if cmd=='missing':
    name=sys.argv[2]; a=int(sys.argv[3]) if len(sys.argv)>3 else 0; b=int(sys.argv[4]) if len(sys.argv)>4 else 99999
    src=parse(f'tr/src/{name}.txt'); ja=dict((k,v) for k,v in parse(f'tr/ja/{name}.txt'))
    miss=[(k,v) for k,v in src if k not in ja]
    for k,v in miss[a:b]: print(f'@@ {k}\n{v}\n')
    print('#missing',len(miss),file=sys.stderr)
elif cmd=='merge':
    # merge translations from file(s) into tr/ja/name in src order; keep existing
    name=sys.argv[2]
    src=parse(f'tr/src/{name}.txt'); ja=dict((k,v) for k,v in parse(f'tr/ja/{name}.txt'))
    new={}
    for f in sys.argv[3:]:
        for k,v in parse(f): new[k]=v
    o=[]
    for k,v in src:
        t=ja.get(k)
        if t is None: t=new.get(k)
        if t is None: continue
        o.append(f'@@ {k}\n{t}\n')
    open(f'tr/ja/{name}.txt','w',encoding='utf-8').write('\n'.join(o))
    print('written',len(o),'of',len(src))
