import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
from PIL import Image
import glob,os
for _f in glob.glob(f'{JJP_SCR}/s/q*.png'): os.remove(_f)
g=GBA(f'{JJP_ROOT}/work/journey_jp.gba'); g.load_state(sys.argv[1])
g.hold('none')
shots=[]
for step in sys.argv[2].split():
    k,n=(step.split('*')+['1'])[:2]
    for _ in range(int(n)):
        if k=='W': g.run(int(sys.argv[4]) if len(sys.argv)>4 else 40)
        else: g.press(k,6,30); g.run(20)
        f=f'{JJP_SCR}/s/q%02d.png'%len(shots); g.shot(f); shots.append(f)
if len(sys.argv)>3 and sys.argv[3]!='-': g.save_state(sys.argv[3])
cols=4
im=Image.new('RGB',(240*cols,160*((len(shots)+cols-1)//cols)))
for i,f in enumerate(shots): im.paste(Image.open(f),(240*(i%cols),160*(i//cols)))
im.save(f'{JJP_SCR}/s/seq.png')
