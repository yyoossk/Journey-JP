import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import collections
r=collections.defaultdict(dict)
for l in open(f'{JJP_SCR}/sp/rt/all.out'):
    p=l.split()
    if len(p)>=4 and p[1] in ('new','ref'):
        r[p[0]][p[1]]=(int(p[2]),p[3:])
same=diff=0; reads=[]
for k,v in r.items():
    if 'new' in v and v['new'][0]: reads.append(k)
    if 'new' in v and 'ref' in v:
        a,b=v['new'][1],v['ref'][1]
        if a==b: same+=1
        else: diff+=1; print('DIFF',k,[i for i,(x,y) in enumerate(zip(a,b)) if x!=y])
print('same',same,'diff',diff,'reads',reads)
