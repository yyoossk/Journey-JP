import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
g=G('jp','gv56')
b=b'\x44'+struct.pack('<HH',57,3)+b'\x02\x00\x00\x00'
for k in range(0,8,4): g.w32(BUF+k,struct.unpack_from('<I',b,k)[0])
g.call(0x0822711C|1,BUF)
for a in (0x8000000,0x80000C0):
    g.load_state(SS+'/gv56.jp.ss')
    for k in range(0,8,4): g.w32(BUF+k,struct.unpack_from('<I',b,k)[0])
    g.call(0x0822711C|1,BUF)
    print(hex(a),g.bp(a,4000000,'/tmp/final_a/bp.log')); print(open('/tmp/final_a/bp.log').read()[:300])
