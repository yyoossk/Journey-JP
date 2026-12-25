# python3 sq.py rom in.ss out.ss name "tokens"   tokens: a b s(start) se u d l r R L wN  .=shot  xN repeat prefix e.g. a*5
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
rom,ins,outs,name,toks=sys.argv[1:6]
g=GBA(rom); g.load_state(ins); g.hold('none')
K={'a':'a','b':'b','s':'start','se':'select','u':'up','d':'down','l':'left','r':'right','R':'r','L':'l'}
n=0
for t in toks.split():
    rep=1
    if '*' in t: t,rep=t.split('*'); rep=int(rep)
    for _ in range(rep):
        if t=='.':
            g.shot(f'{JJP_SCR}/fixfb_w/s/%s_%02d.png'%(name,n)); n+=1
        elif t[0]=='w': g.run(int(t[1:]))
        elif t[0]=='h':  # hDIR:frames
            k,f=t[1:].split(':'); g.hold(K[k]); g.run(int(f)); g.hold('none'); g.run(8)
        else: g.press(K[t],6,20); g.run(30)
g.save_state(outs); print('shots',n)
