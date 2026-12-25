import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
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
s,o=parse(f'{JJP_ROOT}/tr/src/{name}.txt')
try: j,_=parse(f'{JJP_ROOT}/tr/ja/{name}.txt')
except FileNotFoundError: j={}
n,_=parse(new)
out=[];miss=[]
for k in o:
    if k in j and j[k].strip(): v=j[k]
    elif k in n: v=n[k]
    else: miss.append(k); continue
    out.append(f'@@ {k}\n{v}\n')
extra=[k for k in n if k not in s]
open(f'{JJP_ROOT}/tr/ja/{name}.txt','w',encoding='utf-8').write('\n'.join(out))
print('missing',miss,'extra',extra,'total',len(out),'/',len(o))
