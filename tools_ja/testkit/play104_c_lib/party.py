import struct
ORDER = [[0,0,0,0,0,0,1,1,2,3,2,3,1,1,2,3,2,3,1,1,2,3,2,3],
         [1,1,2,3,2,3,0,0,0,0,0,0,2,3,1,1,3,2,2,3,1,1,3,2],
         [2,3,1,1,3,2,2,3,1,1,3,2,0,0,0,0,0,0,3,2,3,2,1,1],
         [3,2,3,2,1,1,3,2,3,2,1,1,3,2,3,2,1,1,0,0,0,0,0,0]]
PARTY=0x2036130
def decode(m):
    pers,otid=struct.unpack_from('<II',m,0); key=pers^otid
    raw=bytearray(48)
    for i in range(12):
        struct.pack_into('<I',raw,4*i,struct.unpack_from('<I',m,0x20+4*i)[0]^key)
    sub=[raw[12*ORDER[t][pers%24]:12*ORDER[t][pers%24]+12] for t in range(4)]
    sp=struct.unpack_from('<H',sub[0],0)[0]&0x7FF
    mv=[struct.unpack_from('<H',sub[1],2*i)[0]&0x7FF for i in range(4)]
    return sp,mv
