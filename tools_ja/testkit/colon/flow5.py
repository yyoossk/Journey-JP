import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,os; sys.path.insert(0,f'{JJP_TK}/colon/lib'); from j import *
sys.path.insert(0,f'{JJP_ROOT}/tools_ja'); from charmap import dec
j=J(sys.argv[3] if len(sys.argv)>3 else f'{JJP_SCR}/final_a/ss/team.jp.ss')
j.g.rwatch(f'{JJP_SCR}/colon/rw5.txt')
for i,k in enumerate(sys.argv[1].split()):
    if k.startswith('w'): j.run(int(k[1:])); continue
    j.press(k,40); j.shot('%s_%02d'%(sys.argv[2],i))
j.g.rlog(f'{JJP_SCR}/colon/rl_%s.txt'%sys.argv[2])
d=open(f'{JJP_ROOT}/roms/journey_v104.gba','rb').read()
R=[tuple(int(x,16) for x in l.split()) for l in open(f'{JJP_SCR}/colon/rw5.txt')]
hit=set()
for l in open(f'{JJP_SCR}/colon/rl_%s.txt'%sys.argv[2]):
    p=l.split()
    if len(p)<2: continue
    a=int(p[1],16)
    for lo,hi in R:
        if lo<=a<=hi: hit.add(lo)
for lo in sorted(hit): o=lo-0x8000000; print(sys.argv[2],hex(o),repr(dec(d[o:d.index(b'\xff',o)])))
