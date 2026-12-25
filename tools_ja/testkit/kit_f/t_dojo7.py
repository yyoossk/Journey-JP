import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from k import *
m = M('dojo_ac', ('base',), 'dojo7')
g = m.G['base']
m.script(b'\x25' + struct.pack('<H', 0x2AD) + b'\x27', press=False)
for gg in m.G.values(): gg.press('a', 6, 20)
n = g.bp(0x0A1EA970, 40000000, f'{JJP_SCR}/kitf/bp.txt')
print(n); print(open(f'{JJP_SCR}/kitf/bp.txt').read()[:3000])
