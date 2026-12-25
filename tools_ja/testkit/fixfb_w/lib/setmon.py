# setmon.py in out slot species exp friendship [moves]
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct; sys.path.insert(0,f'{JJP_TK}/fixfb_w/lib'); from j import *; import team
st,out=sys.argv[1:3]; slot,sp,exp,fr=map(int,sys.argv[3:7])
j=J(st); base=j.rd(team.PARTY,100)
b=bytearray(team.make(slot,sp,[33,45,0,0],base,ROMD))
# re-encode with exp/friendship: decode, patch, encode
pers,otid=struct.unpack_from('<II',b,0); key=pers^otid
raw=bytearray(48)
for i in range(12): struct.pack_into('<I',raw,4*i,struct.unpack_from('<I',b,0x20+4*i)[0]^key)
p0=team.ORDER[0][pers%24]
struct.pack_into('<I',raw,12*p0+4,exp); raw[12*p0+9]=fr
ck=0
for i in range(12):
    v=struct.unpack_from('<I',raw,4*i)[0]; ck+=(v&0xFFFF)+(v>>16)
struct.pack_into('<H',b,0x1C,ck&0xFFFF)
for i in range(12): struct.pack_into('<I',b,0x20+4*i,struct.unpack_from('<I',raw,4*i)[0]^key)
for i,c in enumerate(b): j.g.w8(team.PARTY+100*slot+i,c)
j.g.call(0x081EDDF1,team.PARTY+100*slot); j.run(5); j.save(out)
print(j.rd(team.PARTY+100*slot+0x50,8).hex())
