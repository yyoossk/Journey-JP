import sys,struct; sys.path.insert(0,'/tmp/fixfa'); from fa import *
g=G('jp','team'); g.run(300); g.keys('S D A w60 A w30 A w200')
ram=g.rd(0x2000000,0x40000)
k=ram.find(bytes.fromhex('0007030d0902fa00'))
print(hex(0x2000000+k))
# scan backwards for windows array of 12-byte stride
base=k
while True:
    t=ram[base-12:base-4]
    if t[0]<4 and 0<t[3]<=32 and 0<t[4]<=20: base-=12
    else: break
for i in range(12):
    t=ram[base+12*i:base+12*i+12]; print(i, t[:8].hex(), struct.unpack('<6BH',t[:8]))
