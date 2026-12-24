from f import *
import json
N=json.load(open('/tmp/final_d/items.json'))
m=M('craft2a',('jp',),'bagram2')
t='jp'; s1=m.sb1(t); d=m.rd(t,s1,0x1000)
key=struct.unpack_from('<H',d,0x576)[0]^5
print('key',hex(key))
prev=None
for o in range(0x300,0xC00,4):
    it,q=struct.unpack_from('<HH',d,o); qq=q^key
    if it and it<1100 and qq<1000: print(hex(o),it,qq,N.get(str(it),['?'])[0])
