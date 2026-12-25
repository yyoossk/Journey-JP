import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os
sys.path.insert(0, f'{JJP_ROOT}/tools_ja')
import build as B
r = B.Rom(open(B.SRC, 'rb').read())
class FT:
    def strings(s, n): return []
miss=[]
print(B.patch_names(r, FT(), *B.load_names(), miss), len(miss))
import collections; print(collections.Counter(m[0] for m in miss)); print(miss[:10])
