import sys,struct; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *
sys.path.insert(0,'/tmp/play104_c/lib'); from party import decode
g=G('e4',sav='/tmp/v104/t.sav'); g.run(400)
for i in range(12): g.pk('a',1,60)
g.run(200)
print(g.rd(0x2036120,16).hex())
for i in range(6):
    m=g.rd(0x2036130+100*i,100); print(i,decode(m), m[0x54], struct.unpack_from('<H',m,0x56))
g.st('t104')
j=G('jp','intro3'); print(j.rd(0x2036120,16).hex())
e=G('en','intro3'); print(e.rd(0x203c004,16).hex())
