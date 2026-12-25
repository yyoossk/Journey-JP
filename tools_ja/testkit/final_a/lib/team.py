import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from fa import *
T104=None
def team_bytes():
    a=G('e4','t104'); d=a.rd(0x2036130,600); a.close(); return d
def reown(m,otid,otname,lang=None):
    m=bytearray(m); pers,old=struct.unpack_from('<II',m,0)
    k0=pers^old; k1=pers^otid
    for i in range(12):
        w=struct.unpack_from('<I',m,0x20+4*i)[0]^k0^k1
        struct.pack_into('<I',m,0x20+4*i,w)
    struct.pack_into('<I',m,4,otid); m[0x14:0x1b]=otname
    if lang is not None: m[0x12]=lang
    return bytes(m)
def give(g,party_addr,count_addr,d):
    me=g.rd(party_addr,100); otid=struct.unpack_from('<I',me,4)[0]; nm=me[0x14:0x1b]; lang=me[0x12]
    out=b''.join(reown(d[100*i:100*i+100],otid,nm,lang) for i in range(6))
    for i in range(0,600,4): g.w32(party_addr+i,struct.unpack_from('<I',out,i)[0])
    g.w8(count_addr,6)
if __name__=='__main__':
    d=team_bytes()
    j=G('jp','intro3'); give(j,0x2036130,0x203611c,d); j.st('team'); 
    j.pk('start',1,60); j.sh('tm_start'); j.pk('a',1,60); j.sh('tm_party')
