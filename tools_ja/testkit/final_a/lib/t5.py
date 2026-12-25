import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from fa import *
from team import *
e=G('en','intro3'); print(e.rd(0x2005550,0x18).hex())
d=team_bytes()
give(e,0x2005568,0x2005554,d); e.st('team')
e.pk('start',1,60); e.sh('tm_start'); e.pk('down',1,30); e.pk('a',1,90); e.sh('tm_party')
