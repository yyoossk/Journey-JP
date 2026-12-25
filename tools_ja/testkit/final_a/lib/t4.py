import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from fa import *
e=G('en','intro3'); ew=e.rd(0x2000000,0x40000)
for pat in (bytes([0xBC,0xE9,0xE0,0xD6,0xD5]),bytes([0xBC,0xCF,0xC6,0xBC,0xBB])):
    i=0
    while True:
        i=ew.find(pat,i+1)
        if i<0: break
        print(hex(0x2000000+i), ew[i-8:i+0x60].hex())
