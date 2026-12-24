import sys,struct; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *
for v,nm in (('en',bytes([0xBB,0xD5,0xD5,0xD5,0xD5,0xD5,0xD5])),('jp',None)):
    g=G(v,'intro3'); ew=g.rd(0x2000000,0x40000)
    if nm is None:
        nm=g.rd(g.r32(0x30054d8),7)
    print(v,'name',nm.hex())
    i=0
    while True:
        i=ew.find(nm,i+1)
        if i<0: break
        print(v,hex(0x2000000+i))
