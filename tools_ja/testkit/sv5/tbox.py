import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import struct,random,shutil,sys
S={l.split()[0]:int(l.split()[1],16)+0x8000001 for l in open(f'{JJP_SCR}/sv5/syms.txt')}
shutil.copy(f'{JJP_SCR}/sv5/ngx.sav',f'{JJP_SCR}/sv5/tb.sav')
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/tb.sav'); g.load_state(f'{JJP_SCR}/sv5/n6.ss'); g.run(5)
sb1=g.r32(0x30054DC); st=g.r32(0x30054E0)
party=0x2036130
BUF=0x0203F800
random.seed(1)
slots=[(0,0),(0,29),(5,7),(13,29),(15,0),(16,12),(17,3),(17,29),(18,0),(18,15),(19,1),(19,29),(20,10),(21,0),(21,29)]
REQ=[(19,'H',None),(20,'H',None),(21,'H',None),(33,'B',None),(36,'B',None),(48,'B',31),(49,'B',31),(53,'B',31),(39,'B',None),(47,'B',12),(45,'B',100),(55,'B',2),(74,'B',1),(90,'B',1),(99,'B',17)]
exp={}
for (b,p) in slots:
    g.call(S['SetBoxMonAt'], b, p, party)
    nick=bytes([random.randint(0x01,0x50) for _ in range(10)])
    for i,c in enumerate(nick): g.w8(BUF+i,c)
    g.call(S['SetBoxMonDataAt'], b, p, 16, BUF)
    for req,t,mx in REQ:
        v=random.randint(0, mx if mx is not None else (255 if t=='B' else 900))
        if req==19: v=random.randint(1,600)
        g.w32(BUF+0x20, v)
        g.call(S['SetBoxMonDataAt'], b, p, req, BUF+0x20)
    ptr=int(g.call(S['GetBoxedMonPtr'], b, p).split()[0],16)
    exp[(b,p)]=g.read(ptr,80,tmp=f'{JJP_SCR}/sv5/_x.bin')
# 名前・かべがみ
for b in (15,20,21):
    for i,c in enumerate(b'\x41\x42\x43'+bytes([0x01+b])+b'\xff'): g.w8(st+4+9*b+i,c)
    g.w8(st+0xCA+b, b%16)
names={b:g.read(st+4+9*b,9,tmp=f'{JJP_SCR}/sv5/_n.bin') for b in range(22)}
walls=g.read(st+0xCA,22,tmp=f'{JJP_SCR}/sv5/_w.bin')
print('count', [int(g.call(S['CountMonsInBox'],b).split()[0],16) for b in range(22)])
print('save', g.call(0x8220F0D, 0)); g.run(30); g.close()
g=boot(f'{JJP_SCR}/sv5/full.gba',f'{JJP_SCR}/sv5/tb.sav','z')
for i in range(15): g.press('B'); g.run(40)
g.shot(f'{JJP_SCR}/sv5/tb_after.png'); g.save_state(f'{JJP_SCR}/sv5/tb_loaded.ss')
st=g.r32(0x30054E0)
bad=0
for k,v in exp.items():
    ptr=int(g.call(S['GetBoxedMonPtr'], *k).split()[0],16)
    now=g.read(ptr,80,tmp=f'{JJP_SCR}/sv5/_x.bin')
    if now!=v: bad+=1; print('diff',k,[i for i in range(80) if now[i]!=v[i]])
print('mons bad',bad,'of',len(exp))
print('names same', all(g.read(st+4+9*b,9,tmp=f'{JJP_SCR}/sv5/_n.bin')==names[b] for b in range(22)))
print('walls same', g.read(st+0xCA,22,tmp=f'{JJP_SCR}/sv5/_w.bin')==walls)
print('count', [int(g.call(S['CountMonsInBox'],b).split()[0],16) for b in range(22)])
