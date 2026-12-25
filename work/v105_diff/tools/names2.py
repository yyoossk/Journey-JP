import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct
sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from charmap import dec
exec(open(f'{JJP_SCR}/v105work/mapdiff.py').read().split("d4=open")[0])
d=open(f'{JJP_ROOT}/roms/journey_v104.gba','rb').read()
T0=0xf8c204-8*0x58
def sec(m):
    p=struct.unpack_from('<I',d,T0+8*m)[0]-0x08000000
    try: return dec(d[p:d.index(b'\xff',p)])
    except: return '?'
print(sec(0),sec(0x57),sec(0x58),sec(0x65))
M=maps(d)
import json
out={}
for k,h in M.items():
    out['%d,%d'%k]=sec(d[h+0x14])
json.dump(out,open(f'{JJP_SCR}/v105work/mapnames.json','w'),ensure_ascii=False)
