import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
from PIL import Image
rom=sys.argv[1]; out=sys.argv[2]
ims=[]
for st,n in (('ss_e4a_16',40),('ss_e4a_18',40)):
    for r,s in ((f'{JJP_ROOT}/roms/journey_v104.gba',st+'.en.ss'),(rom,st+'.jp.ss')):
        g=GBA(r); g.load_state(s); g.run(n); f=f'{JJP_SCR}/fx/_%s_%d.png'%(st,len(ims)); g.shot(f); g.close(); ims.append(f)
im=Image.new('RGB',(484,324),(60,60,60))
for i,f in enumerate(ims): im.paste(Image.open(f),((i%2)*244,(i//2)*164))
im.resize((968,648),Image.NEAREST).save(out)
