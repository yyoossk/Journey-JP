import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import json,re,sys
sys.path.insert(0,f'{JJP_TK}/trw')
def nk(s):
    s=s.lower().replace('’',"'").replace('é','e')
    return re.sub(r'\\[nlp]|\s|\{[^}]*\}|\$','',s)
M=json.load(open(f'{JJP_SCR}/trw/bt.json'))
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
