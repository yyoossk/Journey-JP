import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
for a in (0x80002E0,0x8000334,0x8000330):
    g=G('jp','b11')
    run_script(g,b'\x44'+struct.pack('<HH',12,3),0)
    n=g.bp(a,1500000,'/tmp/final_a/bp.log'); print(hex(a),n); print(open('/tmp/final_a/bp.log').read()[-600:]); g.close()
