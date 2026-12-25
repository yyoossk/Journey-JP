import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/v104')
from m import *
import struct
d=load('journey_v104.gba'); G=groups(d)
def show(grp,num):
    h=G[(grp-34,num)]
    w,hh,blk,_,_=layout(d,h)
    objs,warps,coords,bgs=events(d,h)
    ch={}
    for o in objs: ch[(o['x'],o['y'])]='O'
    for o in warps: ch[(o['x'],o['y'])]='W'
    for o in coords: ch.setdefault((o['x'],o['y']),'c')
    for o in bgs: ch.setdefault((o['x'],o['y']),'s')
    print(grp,num,'sect',hex(sect(d,h)),w,hh)
    print('    '+''.join(str(x//10%10) for x in range(w)))
    print('    '+''.join(str(x%10) for x in range(w)))
    for y in range(hh):
        r=''
        for x in range(w):
            v=struct.unpack_from('<H',blk,2*(y*w+x))[0]
            r+=ch.get((x,y), '#' if v&0xC00 else '.')
        print('%3d '%y+r)
    for k,o in enumerate(objs): print('obj',k,o['x'],o['y'],'gfx',hex(o['gfx']),'scr',hex(o['script']),'flag',hex(o['flag']),'tt',o['ttype'])
    for k,o in enumerate(warps): print('warp',k,o['x'],o['y'],'->',o['grp'],o['num'],o['wid'])
    for o in bgs: print('bg',o['x'],o['y'],o['kind'],hex(o['arg']))
    for o in coords: print('coord',o['x'],o['y'],hex(o['var']),o['val'],hex(o['script']))
show(int(sys.argv[1]),int(sys.argv[2]))
def conns(grp,num):
    h=G[(grp-34,num)]
    c=u32(d,h+12)
    if not c: return []
    n=u32(d,c-R); p=u32(d,c-R+4)-R
    out=[]
    for k in range(n):
        dr,off,gg,nn=struct.unpack_from('<IiBB',d,p+12*k)
        out.append(({1:'S',2:'N',3:'W',4:'E',5:'dive',6:'emerge'}[dr],off,gg,nn))
    return out
print(conns(int(sys.argv[1]),int(sys.argv[2])))
