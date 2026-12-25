import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from fa import *
sys.path.insert(0,f'{JJP_TK}/play104_c_lib'); from party import ORDER
e=G(sys.argv[1],'intro3'); ew=e.rd(0x2000000,0x40000)
for o in range(0,0x40000-100,4):
    pers,otid=struct.unpack_from('<II',ew,o)
    if pers==0 and otid==0: continue
    key=pers^otid; ck=struct.unpack_from('<H',ew,o+0x1c)[0]
    s=0; raw=[]
    for i in range(12):
        w=struct.unpack_from('<I',ew,o+0x20+4*i)[0]^key; raw.append(w); s+=(w&0xffff)+(w>>16)
    if s&0xffff==ck and ck:
        b=b''.join(struct.pack('<I',w) for w in raw); t=ORDER[0][pers%24]
        sp=struct.unpack_from('<H',b,12*t)[0]&0x7ff
        print(hex(0x2000000+o),sp, ew[o+0x54])
