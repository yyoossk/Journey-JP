import sys,struct; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *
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
