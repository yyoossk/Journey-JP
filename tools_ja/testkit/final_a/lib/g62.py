import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
g=G('jp','gv56')
b=b'\x44'+struct.pack('<HH',57,3)+b'\x02\x00\x00\x00'
for k in range(0,8,4): g.w32(BUF+k,struct.unpack_from('<I',b,k)[0])
r=g.call(0x0822711C|1,BUF); print('call',r)
for f in range(6):
    print(f,hex(g.r32(0x3006a1c)),hex(g.pc())); g.run(1)
