import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
SB1=0x030054DC; SB2=0x030054D8
def sb1(g): return struct.unpack('<I',g.read(SB1,4))[0]
def sb2(g): return struct.unpack('<I',g.read(SB2,4))[0]
def pos(g):
    d=g.read(0x2003200,0x24*20)
    for o in range(0x78,len(d)-0x24,0x24):
        if d[o]&1 and d[o+8]==0xff: return struct.unpack_from('<hh',d,o+0x10)
    return (0,0)
def info(g):
    s=sb1(g); b=g.read(s,8)
    return dict(xy=struct.unpack_from('<hh',b,0), map=(b[4],b[5]), pos=pos(g))
