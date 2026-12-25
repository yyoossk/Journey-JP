import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from fa import *
j=G('jp','intro3'); sb=j.r32(0x30054dc); d=j.rd(sb,8); print('jp loc',struct.unpack('<hhBB',d[:6]),hex(sb))
e=G('en','intro3'); iw=e.rd(0x3000000,0x8000)
for o in range(0,0x8000,4):
    p=struct.unpack_from('<I',iw,o)[0]
    if 0x2000000<=p<0x2040000:
        dd=e.rd(p,8)
        if dd[4:6]==d[4:6] and dd[0:4]==d[0:4]: print('cand',hex(0x3000000+o),hex(p))
