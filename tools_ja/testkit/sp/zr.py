import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import re
for f,end in (('journey_v104.gba',0x1FF03DC),('journey_v105.gba',0x1F2E4A8)):
    d=open(f'{JJP_ROOT}/roms/'+f,'rb').read()[:end]
    for th in (64,256,1024,4096):
        t=sum(m.end()-m.start() for m in re.finditer(rb'\x00{%d,}'%th,d))
        t2=sum(m.end()-m.start() for m in re.finditer(rb'\xff{%d,}'%th,d))
        print(f,th,t,t2)
