import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import struct,sys
d=bytearray(open(f'{JJP_SCR}/cr_jp.gba','rb').read())
col=bytes.fromhex(sys.argv[1]); y1=int(sys.argv[2]); y2=int(sys.argv[3]); out=sys.argv[4]
d[0x1FF8000:0x1FF800C]=bytes(8)+col
d[0xF83D4:0xF83D8]=struct.pack('<I',0x09FF8000-0x0+0)  if False else struct.pack('<I',0x08000000+0x1FF8000)
# y line1: movs r3,#0 at 0xF8362 ; line2 movs r3,#0xb at 0xF8392
assert d[0xF8362:0xF8364]==b'\x00\x23' and d[0xF8392:0xF8394]==b'\x0b\x23'
d[0xF8362]=y1; d[0xF8392]=y2
open(out,'wb').write(d)
