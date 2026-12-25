import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
g=GBA(f'{JJP_ROOT}/roms/journey_v104.gba'); g.load_state('t/lb2.ss'); g.run(2)
for base,size in ((0x2000000,0x40000),(0x3000000,0x8000)):
    d=g.read(base,size)
    for mv in (59,585,227):
        p=struct.pack('<H',mv)
        i=d.find(p)
        hits=[]
        while i>=0:
            if i%2==0: hits.append(i)
            i=d.find(p,i+1)
        print(hex(base),mv,len(hits))
    # find Blizzard followed within 8 bytes by Moonblast
    for i in range(0,size-8,2):
        a=struct.unpack_from('<H',d,i)[0]
        if a==59 and struct.unpack_from('<H',d,i+2)[0]==585: print('pair',hex(base+i), d[i-4:i+8].hex())
