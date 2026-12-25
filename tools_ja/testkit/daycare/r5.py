# 5ばんどうろの そだてや（1 ぴき）：play104_b の duo で c_dc0 から ミュウ（けいけんち 117360＝Lv50）を あずけた ステートを作る
#   JPROM=日本語版 OUTST=ステートの名前 python3 r5.py  → work/scratch/fixb/st/<OUTST>.en.ss / .jp.ss
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,os
sys.path.insert(0,f'{JJP_TK}/play104_b')
os.environ.setdefault('JPROM',f'{JJP_SCR}/fixb0.gba')
import duo
duo.D=f'{JJP_TK}/fixb'
from duo import *
import struct
def setexp(d, slot, exp):
    for i, g in enumerate(d.G):
        a = PARTY + 100 * slot
        m = bytearray(d.rd(i, a, 100))
        pid, otid = struct.unpack_from('<II', m, 0)
        key = pid ^ otid
        raw = bytearray(48)
        for k in range(12):
            struct.pack_into('<I', raw, 4 * k, struct.unpack_from('<I', m, 0x20 + 4 * k)[0] ^ key)
        p = ORDER[0][pid % 24]
        struct.pack_into('<I', raw, 12 * p + 4, exp)
        ck = 0
        for k in range(24): ck += struct.unpack_from('<H', raw, 2 * k)[0]
        g.w16(a + 0x1C, ck & 0xFFFF)
        for k in range(12):
            g.w32(a + 0x20 + 4 * k, struct.unpack_from('<I', raw, 4 * k)[0] ^ key)
    return pid
d=Duo('c_dc0')
w=events(d,1)[2]; print(w, d.pos(1))
for g in d.G: g.hold('down'); g.run(30); g.hold('none'); g.run(160)
for g in d.G: g.hold('up'); g.run(30); g.hold('none'); g.run(160)
pid=setexp(d,2,117360)
print(approach(d,4,4,'up'), d.pos(1))
for k,key in enumerate(['a','a','a','a','down','down','a','a','a','a','b','b']):
    d.press(key,1,50)
for i,g in enumerate(d.G):
    sb=g.r32(SBP); buf=d.rd(i,sb,0x4000)
    j=buf.find(struct.pack('<I',pid))
    print('daycare at', i, hex(j))
d.save(os.environ.get('OUTST','dcfix_r5dep'))
