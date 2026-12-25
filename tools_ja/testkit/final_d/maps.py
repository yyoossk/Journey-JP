import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct,json
sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from fr_align import find_map_groups,u32,isp,is_header
d=open(JJP_ROM,'rb').read()
R=0x8000000
T,k=find_map_groups(d)
s=T
while isp(d,u32(d,s-4)) and is_header(d,u32(d,u32(d,s-4)-R)-R): s-=4
print('table',hex(s),'start grp offset',(T-s)//4, 'k',k)
gs=[]; o=s
while isp(d,u32(d,o)) and is_header(d,u32(d,u32(d,o)-R)-R): gs.append(u32(d,o)-R); o+=4
gset=set(gs); out=[]
for gi,g in enumerate(gs):
    j=0
    while True:
        p=g+4*j
        if j and p in gset: break
        v=u32(d,p)
        if not isp(d,v) or not is_header(d,v-R): break
        h=v-R; ev=u32(d,h+4)-R
        no,nw,nc,nb=d[ev:ev+4]
        sec=d[h+0x14]
        # count trainers: obj with trainer type
        op=u32(d,ev+4)-R; tr=0
        for q in range(no):
            if d[op+24*q+12] in (1,3): tr+=1
        out.append((gi,j,sec,no,nw,nb,tr))
        j+=1
json.dump(out,open(f'{JJP_SCR}/final_d/maps.json','w'))
from collections import defaultdict
bysec=defaultdict(list)
for gi,j,sec,no,nw,nb,tr in out: bysec[sec].append('%d:%d(o%d,t%d)'%(gi,j,no,tr))
for s_ in sorted(bysec): print(hex(s_),' '.join(bysec[s_]))
