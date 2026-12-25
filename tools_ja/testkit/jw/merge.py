import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys
def read(p):
    out={};order=[];key=None
    for line in open(p,encoding='utf-8'):
        line=line.rstrip('\n')
        if line.startswith('@@ '): key=line[3:].strip(); order.append(key)
        elif key is not None and line.strip(): out[key]=line; key=None
    return out,order
name=sys.argv[1]; mode=sys.argv[2]
R=f'{JJP_ROOT}/tr/'
src,order=read(R+'src/'+name)
try: ja,_=read(R+'ja/'+name)
except FileNotFoundError: ja={}
if mode=='missing':
    for k in order:
        if k not in ja: print('@@ '+k); print(src[k]); print()
else:
    add,_=read(mode)
    for k in add:
        if k in ja and ja[k]!=add[k]: print('CONFLICT',k); sys.exit(1)
        if k not in src: print('NOSRC',k); sys.exit(1)
    ja.update(add)
    with open(R+'ja/'+name,'w',encoding='utf-8') as f:
        f.write('\n\n'.join('@@ %s\n%s'%(k,ja[k]) for k in order if k in ja)+'\n')
    print('missing:',[k for k in order if k not in ja])
