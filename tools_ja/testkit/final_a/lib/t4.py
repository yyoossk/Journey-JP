import sys,struct; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *
e=G('en','intro3'); ew=e.rd(0x2000000,0x40000)
for pat in (bytes([0xBC,0xE9,0xE0,0xD6,0xD5]),bytes([0xBC,0xCF,0xC6,0xBC,0xBB])):
    i=0
    while True:
        i=ew.find(pat,i+1)
        if i<0: break
        print(hex(0x2000000+i), ew[i-8:i+0x60].hex())
