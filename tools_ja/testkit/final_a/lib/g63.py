import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
g=G('jp','gv56')
b=b'\x44'+struct.pack('<HH',57,3)+b'\x02\x00\x00\x00'
for k in range(0,8,4): g.w32(BUF+k,struct.unpack_from('<I',b,k)[0])
g.call(0x0822711C|1,BUF)
print(g.bp(0x08189B3C,400000,'/tmp/final_a/bp.log')); print(open('/tmp/final_a/bp.log').read()[-1500:])
