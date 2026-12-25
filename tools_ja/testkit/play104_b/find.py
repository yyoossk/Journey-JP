import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
g=GBA(f'{JJP_SCR}/jp104_a.gba'); g.load_state(f'{JJP_SCR}/play104_b/t3_jp.ss')
sb=g.r32(0x30054dc); x,y=struct.unpack('<hh',g.read(sb,4,tmp=f'{JJP_SCR}/play104_b/_d.bin')); print('pos',x,y)
ew=g.read(0x2000000,0x40000,tmp=f'{JJP_SCR}/play104_b/_d.bin')
for o in range(0,len(ew)-0x24,4):
    if ew[o]&1 and struct.unpack_from('<hh',ew,o+0x10)==(x+7,y+7) and ew[o+8]==0xff:
        print('obj?',hex(0x2000000+o))
iw=g.read(0x3000000,0x8000,tmp=f'{JJP_SCR}/play104_b/_d.bin')
hdr=g.r32(0x2005298)
for o in range(0,len(iw)-12,4):
    w,h,p=struct.unpack_from('<iiI',iw,o)
    if 10<w<300 and 10<h<300 and 0x2000000<=p<0x2040000: print('layout?',hex(0x3000000+o),w,h,hex(p))
