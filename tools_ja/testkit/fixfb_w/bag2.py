import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/fixfb_w/lib'); from j import *
from PIL import Image
j=J(f'{JJP_SCR}/fixfb_w/bagopen.ss',out=f'{JJP_SCR}/fixfb_w/ft')
for k in range(4): j.press('left',50)
j.press('down',40); f=j.shot('lux')
Image.open(f).resize((480,320),Image.NEAREST).save(f'{JJP_SCR}/fixfb_w/lux_zoom.png')
