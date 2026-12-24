import sys,os; sys.path.insert(0,'/tmp/colon/lib'); from j import *
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja'); from charmap import enc
j=J('/tmp/colon/s/gc_colon.ss')
BUF=0x0203F000
def gsw(font,s,ls=0):
    b=enc(s)+b'\xff'
    for i,x in enumerate(b): j.g.w8(BUF+i,x)
    r=int(j.g.call(0x08275225,font,BUF,ls).split()[0],16)
    return r
for s in ['ピ',':','ピンボール ニャース','ピンボール: ニャース','ピンボール:: パウワウ','ピンボール ディグダ:','ピンボール 1234ab','1','a',' ']:
    print(s,[gsw(f,s) for f in (0,1,2,7,8,10,11,12,13,14,15,16)])
print('ls=-1')
for s in ['ピ','ピピ',':','::','1','11']:
    print(s,[gsw(f,s,0xFFFF) for f in (0,1,2,7,8,10,11,12,13,14,15,16)])
