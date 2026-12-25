import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct, os
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/testkit/kit_e')
from f import *
sp=int(sys.argv[1],16); name=sys.argv[2]; keys=sys.argv[3] if len(sys.argv)>3 else 'W120 . A W60 . A W60 .'
m = M('mewtwo', ('ke',), name)
m.script(b'\x25'+struct.pack('<H',sp)+b'\x27')
m.keys(keys)
m.flush(name, 3)
