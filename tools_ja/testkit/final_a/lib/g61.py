import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from fa import *; from scr import *
g=G('jp','gv56')
b=b'\x44'+struct.pack('<HH',57,3)+b'\x02\x00\x00\x00'
for k in range(0,8,4): g.w32(BUF+k,struct.unpack_from('<I',b,k)[0])
g.call(0x0822711C|1,BUF)
for a in (0x8000000,0x80000C0):
    g.load_state(SS+'/gv56.jp.ss')
    for k in range(0,8,4): g.w32(BUF+k,struct.unpack_from('<I',b,k)[0])
    g.call(0x0822711C|1,BUF)
    print(hex(a),g.bp(a,4000000,f'{JJP_SCR}/final_a/bp.log')); print(open(f'{JJP_SCR}/final_a/bp.log').read()[:300])
