import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
from PIL import Image
import sys
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/tb.sav'); g.load_state(sys.argv[1]); g.run(2)
keys=sys.argv[2].split(',')
w=Image.new('RGB',(240*4,160*((len(keys)+3)//4)))
for i,k in enumerate(keys):
    g.press(k); g.run(60)
    ch=g.r32(0x203C2EC+0xC); print(k, g.r8(ch+0x10))
    g.shot(f'{JJP_SCR}/sv5/_k.png'); w.paste(Image.open(f'{JJP_SCR}/sv5/_k.png'),((i%4)*240,(i//4)*160))
w.save(sys.argv[3]); g.save_state(f'{JJP_SCR}/sv5/chk.ss')
