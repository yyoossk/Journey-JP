import sys; sys.path.insert(0,'/tmp/fixw')
from emu import E, BUF
from charmap import enc
e=E('/tmp/fixfb.gba')
def W(s,f=2):
    e.wbytes(BUF,enc(s)+b'\xff'); return e.call(0x08275225,f,BUF,0)
for s in sys.argv[1:]:
    print(repr(s),[W(s,f) for f in (0,1,2)])
