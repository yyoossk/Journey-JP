import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,os;sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
for st in ['saf','saf2','saf3','saf4','bt','bt_menu','v101_bt']:
  for rom,t in ((f'{JJP_ROOT}/roms/journey.gba','a'),(f'{JJP_ROOT}/roms/journey_v104.gba','b')):
    g=GBA(rom); g.load_state(f'{JJP_TK}/v104%s.ss'%st); g.run(30); g.shot(f'{JJP_SCR}/jpb/st_%s_%s.png'%(st,t)); g.close()
