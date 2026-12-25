import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness'); sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from gba import GBA
from charmap import enc
rom=f'{JJP_SCR}/fixb1.gba'
g=GBA(rom); g.load_state(f'{JJP_SCR}/fixb/st/fb_gc1.jp.ss'); g.run(5)
BUF=0x0203FD00
for s in ['ピンボール:ニャース','スロットマシン','ア','ー',':',' ','ニャース','ピンボール']:
    b=enc(s)+b'\xff'
    for i,x in enumerate(b): g.w8(BUF+i,x)
    for font in (1,2):
        print(s,font,g.call(0x08275225,font,BUF,0))
