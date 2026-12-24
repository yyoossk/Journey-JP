import json,sys,re
D=json.load(open('work/fr_us_jp.json'))
M=json.load(open('/tmp/jw/maps.json'))
def n(s): return re.sub(r'\s+',' ',s.lower().replace('’',"'").replace('\\n',' ').replace('\\l',' ').replace('\\p',' ')).strip()
N={}
for k,v in D.items(): N.setdefault(n(k),v)
for k,v in M.items(): N.setdefault(n(k),v)
name=sys.argv[1]
import importlib.util
exec(open('/tmp/jw/tr.py').read().split("cmd=sys.argv[1]")[0])
src=parse(f'tr/src/{name}.txt'); ja=dict(parse(f'tr/ja/{name}.txt'))
hit=0
for k,v in src:
    if k in ja: continue
    if n(v) in N: hit+=1; print(f'{k}\t{v}\t{N[n(v)]}')
print('hits',hit,file=sys.stderr)
