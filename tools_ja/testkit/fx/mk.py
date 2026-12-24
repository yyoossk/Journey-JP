import struct,sys
d=bytearray(open('/tmp/cr_jp.gba','rb').read())
col=bytes.fromhex(sys.argv[1]); y1=int(sys.argv[2]); y2=int(sys.argv[3]); out=sys.argv[4]
d[0x1FF8000:0x1FF800C]=bytes(8)+col
d[0xF83D4:0xF83D8]=struct.pack('<I',0x09FF8000-0x0+0)  if False else struct.pack('<I',0x08000000+0x1FF8000)
# y line1: movs r3,#0 at 0xF8362 ; line2 movs r3,#0xb at 0xF8392
assert d[0xF8362:0xF8364]==b'\x00\x23' and d[0xF8392:0xF8394]==b'\x0b\x23'
d[0xF8362]=y1; d[0xF8392]=y2
open(out,'wb').write(d)
