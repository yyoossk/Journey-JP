import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
g=G('jp','gv50')
for i in range(51,57): run_script(g,b'\x44'+struct.pack('<HH',i,3),3)
g.st('gv56')
for fr in (1,2,3):
    g.load_state(SS+'/gv56.jp.ss')
    b=b'\x44'+struct.pack('<HH',57,3)+b'\x02\x00\x00\x00'
    for k in range(0,8,4): g.w32(BUF+k,struct.unpack_from('<I',b,k)[0])
    g.call(0x0822711C|1,BUF)
    for f in range(12):
        g.run(1); 
    print(fr,hex(g.r32(0x3006a1c)), hex(g.pc()))
