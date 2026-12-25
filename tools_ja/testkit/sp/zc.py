import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import numpy as np, re
d=open(f'{JJP_ROOT}/roms/journey_v104.gba','rb').read()
z=np.load(f'{JJP_SCR}/sp/ptrs.npz'); pos,tg=z['pos'],z['tg']
code=(pos%4==0)&(pos<0x2DD508)
for mm in sorted(re.finditer(rb'\x00{8192,}',d),key=lambda m:m.start()-m.end()):
    s,e=mm.start(),mm.end()
    sel=code&(tg>=s-0x2000)&(tg<e)
    print(hex(s),hex(e),e-s,[(hex(int(p)),hex(int(t))) for p,t in zip(pos[sel][:6],tg[sel][:6])], int(sel.sum()))
