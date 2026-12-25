import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
from PIL import Image
g=GBA(f'{JJP_ROOT}/work/journey_jp.gba'); g.load_state(sys.argv[1])
shots=[]
# steps: "U60 A B30 ..." direction letter+frames hold, A/B press
for st in sys.argv[2].split():
    k=st[0]; n=int(st[1:] or 1)
    m={'U':'up','D':'down','L':'left','R':'right'}
    if k in m:
        g.hold(m[k]); g.run(n); g.hold('none'); g.run(10)
    elif k=='W': g.run(n)
    else:
        for _ in range(n): g.press({'A':'a','B':'b','S':'start'}[k],6,30); g.run(20)
    f=f'{JJP_SCR}/s/w%02d.png'%len(shots); g.shot(f); shots.append(f)
if sys.argv[3]!='-': g.save_state(sys.argv[3])
cols=4
im=Image.new('RGB',(240*cols,160*((len(shots)+cols-1)//cols)))
for i,f in enumerate(shots): im.paste(Image.open(f),(240*(i%cols),160*(i//cols)))
im.save(f'{JJP_SCR}/s/walk.png')
