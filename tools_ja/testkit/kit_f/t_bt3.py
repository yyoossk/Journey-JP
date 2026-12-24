# たたかいの へや：7 にん かちぬく → ロビーで ごほうび
from k import *
import sys
st = sys.argv[1] if len(sys.argv) > 1 else 'bt_room_open'
m = M(st, ('jp',), 'bt3')
g = m.G['jp']
for b in range(7):
    m.keys('A W40')
    m.run(200)
    lv = [m.rd('jp', 0x02036130 + 600 + 100 * s, 0x58)[0x54] for s in range(3)]
    sp = m.rd('jp', DOJO + 0x12C, 0x6C)
    print('battle', b + 1, 'enemy lv', lv, 'cnt', g.r8(0x0203611C + 1), 'mode', g.r8(MODE), 'wins', g.r16(DOJO + 4), 'party', g.r8(0x0203611C))
    F.battle_loop(m, 'jp', 'bt3b%d' % b, every=50)
    m.keys('.')
    if b < 6:
        m.keys('A W40 A W40 . A W60')     # かいふく… → はい
print('vars', [hex(m.getvar('jp', v)) for v in (0x40C7, 0x40C8, 0x40C9, 0x40CC, 0x40BD, 0x40BF)])
for i in range(8): m.keys('A W60 .')
print(m.loc(), 'party', g.r8(0x0203611C), 'dojo', g.r16(DOJO))
print('vars', [hex(m.getvar('jp', v)) for v in (0x40C7, 0x40C8, 0x40C9, 0x40CC, 0x40BD, 0x40BF)])
m.save('bt_after7')
m.flush('bt3', 4)
