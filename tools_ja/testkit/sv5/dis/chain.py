import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,re,bisect;sys.path.insert(0,f'{JJP_TK}/sv5/dis');from lib import *
d=V4()
sites=[i for i,ins in enumerate(d.ins) if ins.startswith('ldr') and 'pc,' in ins and d.lit(i)==0x30054E0]
for i in sites:
    rS=d.ins[i].split()[1].rstrip(',')
    out=[]
    for j in range(i+1,i+40):
        ins=d.ins[j]
        m=re.match(r'ldr\s+(r\d+), \[%s(?:, #0x0)?\]$'%rS,ins)
        if m:
            rB=m.group(1); out.append(('%x'%d.addr[j],ins))
            for k in range(j+1,j+14):
                if re.search(r'\b%s\b'%rB,d.ins[k]): out.append(('%x'%d.addr[k],d.ins[k]))
            break
    print('== site %x func %x: %s'%(d.addr[i],d.func(d.addr[i]),' | '.join(a+' '+b.replace('\t',' ') for a,b in out[:6])))
