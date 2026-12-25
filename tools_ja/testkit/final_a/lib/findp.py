import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from fa import *
for v,nm in (('en',bytes([0xBB,0xD5,0xD5,0xD5,0xD5,0xD5,0xD5])),('jp',None)):
    g=G(v,'intro3'); ew=g.rd(0x2000000,0x40000)
    if nm is None:
        nm=g.rd(g.r32(0x30054d8),7)
    print(v,'name',nm.hex())
    i=0
    while True:
        i=ew.find(nm,i+1)
        if i<0: break
        print(v,hex(0x2000000+i))
