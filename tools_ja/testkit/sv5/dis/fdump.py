import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,bisect;sys.path.insert(0,f'{JJP_TK}/sv5/dis');from lib import *
d=V4() if sys.argv[1]=='4' else V5()
for x in sys.argv[2:]:
    f=int(x,16); nf=d.fs[bisect.bisect_right(d.fs,f)]
    i=d.idx(f); j=d.idx(nf)
    print('== %x size %x callers %d'%(f,nf-f,d.ncallers(f)))
    for k in range(i,j):
        ins=d.ins[k]; v=d.lit(k) if ('pc,' in ins and ins.startswith('ldr')) else None
        print('%x %s%s'%(d.addr[k]&0xffff,ins.replace('\t',' ')[:34],'  ='+hex(v) if v is not None else ''))
