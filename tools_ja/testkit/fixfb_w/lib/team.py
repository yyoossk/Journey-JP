import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct; sys.path.insert(0,f'{JJP_TK}/fixfb_w/lib'); from j import *
ORDER = [[0,0,0,0,0,0,1,1,2,3,2,3,1,1,2,3,2,3,1,1,2,3,2,3],
         [1,1,2,3,2,3,0,0,0,0,0,0,2,3,1,1,3,2,2,3,1,1,3,2],
         [2,3,1,1,3,2,2,3,1,1,3,2,0,0,0,0,0,0,3,2,3,2,1,1],
         [3,2,3,2,1,1,3,2,3,2,1,1,3,2,3,2,1,1,0,0,0,0,0,0]]
PARTY=0x2036130; COUNT=0x203611C; SPI=0x9C5278
TEAM = [
    (150, [540, 396, 58, 105]),
    (384, [620, 245, 89, 349]),
    (151, [15, 57, 70, 19]),
    (249, [249, 127, 148, 291]),
    (250, [431, 221, 413, 29]),
    (383, [619, 230, 91, 250]),
]
def make(slot,species,moves,base,rom):
    otid=struct.unpack_from('<I',base,4)[0]; lang=base[0x12]; otname=base[0x14:0x1B]
    pers=0x10000*(slot+1)*25
    info=SPI+0x108*species
    name=rom[info+44:info+44+13].split(b'\xff')[0][:10]
    sub=[bytearray(12) for _ in range(4)]
    sub[0][0:2]=struct.pack('<H',species&0x7FF)
    sub[0][4:8]=struct.pack('<I',2000000)
    sub[0][8]=0xFF; sub[0][9]=255; sub[0][10:12]=struct.pack('<H',4)
    for i,m in enumerate(moves):
        sub[1][2*i:2*i+2]=struct.pack('<H',m&0x7FF); sub[1][8+i]=40
    sub[2][0:6]=bytes([252]*6)
    sub[3][2:4]=struct.pack('<H',100)
    struct.pack_into('<I',sub[3],4,sum(31<<(5*k) for k in range(6)))
    raw=bytearray(48)
    for t in range(4):
        p=ORDER[t][pers%24]; raw[12*p:12*p+12]=sub[t]
    ck=0
    for i in range(12):
        v=struct.unpack_from('<I',raw,4*i)[0]; ck+=(v&0xFFFF)+(v>>16)
    ck&=0xFFFF; key=pers^otid
    enc=bytearray(48)
    for i in range(12): struct.pack_into('<I',enc,4*i,struct.unpack_from('<I',raw,4*i)[0]^key)
    m=bytearray(100)
    struct.pack_into('<II',m,0,pers,otid)
    m[8:18]=(name+b'\xff'*10)[:10]; m[0x12]=lang; m[0x13]=0x02; m[0x14:0x1B]=otname
    struct.pack_into('<HH',m,0x1C,ck,0); m[0x20:0x50]=enc
    struct.pack_into('<IB',m,0x50,0,100)
    return bytes(m)
if __name__=='__main__':
    j=J(sys.argv[1]); rom=ROMD
    base=j.rd(PARTY,100)
    for s,(sp,mv) in enumerate(TEAM):
        b=make(s,sp,mv,base,rom)
        for i,c in enumerate(b): j.g.w8(PARTY+100*s+i,c)
        print(j.g.call(0x081EDDF1,PARTY+100*s))
    j.g.w8(COUNT,6)
    for f in range(0x820,0x828): j.setflag(f)
    j.run(5); j.save(sys.argv[2])
    print(j.rd(PARTY+0x50,16).hex())
