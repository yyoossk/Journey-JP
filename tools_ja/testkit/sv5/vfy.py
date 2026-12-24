from boot import *
S={l.split()[0]:int(l.split()[1],16)+0x8000001 for l in open('/tmp/sv5/syms.txt')}
def raw(g,b,p):
    ptr=int(g.call(S['GetBoxedMonPtr'],b,p).split()[0],16); return g.read(ptr,80,tmp='/tmp/sv5/_x.bin')
import shutil; shutil.copy('/tmp/sv5/tb.sav','/tmp/sv5/tbx.sav'); g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/tbx.sav'); g.load_state('/tmp/sv5/tb_loaded.ss'); g.run(2)
before=raw(g,0,0); g.close()
import shutil
g=boot('/tmp/sv5/full.gba','/tmp/sv5/tb.sav','z')
for i in range(15): g.press('B'); g.run(40)
print('count', [int(g.call(S['CountMonsInBox'],b).split()[0],16) for b in range(22)])
print('moved same', raw(g,18,1)==before, 'src empty', raw(g,0,0)[0x13]&2==0)
print('cur', g.r8(g.r32(0x30054E0)))
