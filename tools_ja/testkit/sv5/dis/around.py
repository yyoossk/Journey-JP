import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys;sys.path.insert(0,f'{JJP_TK}/sv5/dis');from lib import *
d=V4() if sys.argv[1]=='4' else V5()
lit=int(sys.argv[2],16); fs=[int(x,16) for x in sys.argv[3].split(',')]; B,A=int(sys.argv[4]),int(sys.argv[5])
for i,ins in enumerate(d.ins):
    if ins.startswith('ldr') and 'pc,' in ins and d.lit(i)==lit and d.func(d.addr[i]) in fs:
        print('== %x in %x'%(d.addr[i],d.func(d.addr[i])))
        for j in range(i-B,i+A):
            ii=d.ins[j]; v=d.lit(j) if ('pc,' in ii and ii.startswith('ldr')) else None
            print('  %x %s%s'%(d.addr[j]&0xfffff,ii.replace('\t',' ')[:32],' ='+hex(v) if v is not None else ''))
