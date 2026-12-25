import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import pickle,struct,subprocess,re
exec(open(f'{JJP_TK}/eng_left/gims.py').read().split('for r in res')[0])
allb=pickle.load(open(f'{JJP_SCR}/engl/allb.pkl','rb'))
def consts(f):
    o=f-0x08000000; out=[]
    for i in range(0,40,2):
        h=rom[o+i]|rom[o+i+1]<<8
        if h&0xF800 in (0x2800,0x3800): out.append(h&0xFF)
        if h==0x4770: break
    return out
for a,f,c,s in res:
    cs=consts(int(f,16))
    print(a,f,[hex(x) for x in cs],[allb.get(x,0) for x in cs],s)
