import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct; sys.path.insert(0,f'{JJP_TK}/fixfa'); from fa import *
g=G('jp','team'); g.run(300); g.keys('S D A w60 A w30 A w200')
ram=g.rd(0x2000000,0x40000)
k=ram.find(bytes.fromhex('0007030d0902fa00'))
print(hex(0x2000000+k))
# scan backwards for windows array of 12-byte stride
base=k
while True:
    t=ram[base-12:base-4]
    if t[0]<4 and 0<t[3]<=32 and 0<t[4]<=20: base-=12
    else: break
for i in range(12):
    t=ram[base+12*i:base+12*i+12]; print(i, t[:8].hex(), struct.unpack('<6BH',t[:8]))
