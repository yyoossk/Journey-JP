import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import sys
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/bag.sav'); g.load_state(sys.argv[1]); g.run(5)
seq=sys.argv[2].split(',')
for j,k in enumerate(seq):
    k,n=(k.split(':')+['1'])[:2]
    for i in range(int(n)): g.press(k,4,20)
    g.run(30); g.shot(f'{JJP_TK}/sv5/c%d.png'%j)
g.save_state(sys.argv[3])
from PIL import Image
ims=[Image.open(f'{JJP_TK}/sv5/c%d.png'%i) for i in range(len(seq))]
W=Image.new('RGB',(240*3,160*((len(seq)+2)//3)));[W.paste(im,(240*(i%3),160*(i//3))) for i,im in enumerate(ims)];W.save(f'{JJP_SCR}/sv5/bs.png')
