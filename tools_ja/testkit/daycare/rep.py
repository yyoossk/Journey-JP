# 2 ひきの そだてや（マップ 59-0）：英語 v1.0.4 の /tmp/v104/b_dep.ss（2 ひき目を あずける前）から 歩数・けいけんちを 入れて 話す
#   python3 rep.py ROM なまえ 歩数 けいけんち|- キー（A/B/u/d の並び。例 AAAAdAAAAAAAAA）
import sys,struct,os;sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness');sys.path.insert(0,'/tmp/v104');sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gba import GBA
import mon
SBP=0x30054dc
rom=sys.argv[1]; tag=sys.argv[2]; steps=int(sys.argv[3]); exp=int(sys.argv[4]) if len(sys.argv)>4 and sys.argv[4]!='-' else None
keys=sys.argv[5] if len(sys.argv)>5 else 'A'*10
g=GBA(rom); g.load_state('/tmp/v104/b_dep.ss')
sb=g.r32(SBP)
if exp is not None:
    m=mon.enc_set_exp(g.read(sb+0x3024,80),exp)
    for i,b in enumerate(m): g.w8(sb+0x3024+i,b)
g.w32(sb+0x30AC,steps)
g.run(10)
K={'A':'A','B':'B','u':'UP','d':'DOWN'}
for i,k in enumerate(keys):
    g.press(K[k]); g.run(80); g.shot('/tmp/dcfix/%s_%02d.png'%(tag,i))
from PIL import Image
ims=[Image.open('/tmp/dcfix/%s_%02d.png'%(tag,i)).convert('RGB') for i in range(len(keys))]
W,H=ims[0].size; o=Image.new('RGB',(W*4,H*((len(ims)+3)//4)))
for i,im in enumerate(ims): o.paste(im,((i%4)*W,(i//4)*H))
o.save('/tmp/dcfix/%s_all.png'%tag)
m=g.read(sb+0x3024,80); print('after exp',mon.dec(m)['exp'], 'steps', g.r32(sb+0x30AC))
P=0x2036130
for s in range(6):
    pm=g.read(P+100*s,100)
    if pm[:4]!=b'\0'*4: print('party',s,mon.dec(pm)['species'],mon.dec(pm)['exp'],'lv',pm[84])
