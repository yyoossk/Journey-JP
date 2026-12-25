import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct; sys.path.insert(0,f'{JJP_TK}/fixfa'); from fa import *
for v,st in (('jp','team'),('en','team'),('en','t105'),('en','o105')):
    g=G(v,st); g.run(60)
    ram=g.rd(0x2000000,0x40000)
    k=ram.find(struct.pack('<I',0x314E524A))
    out=[]
    while k>=0:
        out.append((hex(0x2000000+k),ram[k-4:k+12].hex())); k=ram.find(struct.pack('<I',0x314E524A),k+1)
    print(v,st,out[:6]); g.close()
