"""てもちの 画面（たたかいの 中）の じょうたいの しるし（status_icon_fix.patch_party）。
  python3 t_party_status.py <jp|e4> <ROM> [2]（2：もうどく・ひんし・どく・ねむり・まひ・こおり）→ /tmp/kd/shots/pst_<t>[2].png"""
import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
F = lib.F
t, rom = sys.argv[1], sys.argv[2]
if t != 'e4': F.V[t] = dict(F.V['jp'], rom=rom)
ENEMY, PARTY = 0x02036388, 0x02036130
m = lib.M('home', vers=(t,), tag='bp_'+t)
g = m.G[t]
m.run(400)
m.script(b'\xb6' + struct.pack('<HBHHBH', 19, 5, 0, 0, 0, 0), press=True)
m.run(60); m.keys('B W30 B W30')
STS=(0x08, 0x40, 0x07, 0x20, 0x10, 0x1000) if len(sys.argv)<4 else (0x80, 0x00, 0x08, 0x07, 0x40, 0x20)
for i, st in enumerate(STS):
    g.w32(PARTY + 100 * i + 0x50, st)
if len(sys.argv)>=4: g.w16(PARTY + 100 + 0x56, 0)
m.script(b'\xb7', press=True)
m.run(300); m.keys('B W400')
shots = []
m.keys('D W20 A W150'); shots += m.shot()
m.keys('A W60'); shots += m.shot()
m.keys('A W150'); shots += m.shot()
m.keys('B W90'); shots += m.shot()
lib.sheet(shots, '/tmp/kd/shots/pst_%s%s.png' % (t, sys.argv[3] if len(sys.argv)>3 else ''), cols=3)
print('/tmp/kd/shots/pst_%s.png' % t)
GS=0x02039FF0
spr=m.rd(t,GS,0x44*64)
for i in range(64):
    a0,a1,a2=struct.unpack_from('<HHH',spr,0x44*i)
    if not (spr[0x44*i+0x3E]&1): continue
    shape=a0>>14; size=a1>>14; x=a1&0x1FF; y=a0&0xFF; tile=a2&0x3FF; pal=a2>>12
    print(i,'shape',shape,'size',size,'x',x,'y',y,'tile',hex(tile),'pal',pal, 'cb',hex(struct.unpack_from('<I',spr,0x44*i+0x1C)[0]),'tmpl',hex(struct.unpack_from('<I',spr,0x44*i+0x14)[0]), 'images', hex(struct.unpack_from('<I',spr,0x44*i+0xC)[0]))
open('/tmp/kd/shots/pst_vram_%s.bin'%t,'wb').write(m.rd(t,0x06010000,0x8000))
open('/tmp/kd/shots/pst_objpal_%s.bin'%t,'wb').write(m.rd(t,0x05000200,0x200))
