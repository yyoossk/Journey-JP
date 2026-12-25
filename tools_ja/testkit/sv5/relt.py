import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
from PIL import Image
import sys
rom=sys.argv[1]; S={l.split()[0]:int(l.split()[1],16)+0x8000001 for l in open(f'{JJP_SCR}/sv5/syms.txt')}
g=GBA(rom,sav=f'{JJP_SCR}/sv5/rel.sav'); g.load_state(sys.argv[2]); g.run(2)
setat=0x81FEFF1 if 'nobox' in rom else S['SetBoxMonAt']
g.call(setat,0,0,0x2036130)
g.call(0x82617c1,0); g.run(200)
seq="A,DOWN,DOWN,DOWN,DOWN,A,UP,A,A,A,A".split(',')
w=Image.new('RGB',(240*4,160*3))
for i,k in enumerate(seq):
    g.press(k); g.run(80); g.shot(f'{JJP_SCR}/sv5/_r.png'); w.paste(Image.open(f'{JJP_SCR}/sv5/_r.png'),((i%4)*240,(i//4)*160))
w.save(sys.argv[3])
