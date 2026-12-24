# r5.py の ステートから 歩数・けいけんちを 入れて 話し、画面と ひきとった ポケモンの けいけんち・レベルを出す
#   python3 r5t.py ROM ステート なまえ 歩数 けいけんち|- キー（例 AAAAAAA）。RW=1 で けいけんちの表を 読んだ所を 記録
#   レベルせいげん 15 の セーブ：Lv50＋20000歩 → 直す前「?1」22200円、直したあと 100円・Lv50。Lv10＋20000歩 → 5・600円・Lv15、Lv10＋300歩 → 1・200円・Lv11
import sys,os;sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness');sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gba import GBA
import mon,struct
rom=sys.argv[1]; st=sys.argv[2]; tag=sys.argv[3]; steps=int(sys.argv[4]); exp=None if sys.argv[5]=='-' else int(sys.argv[5])
keys=sys.argv[6]
g=GBA(rom); g.load_state(st)
sb=g.r32(0x30054dc); A=sb+0x3d00
if exp is not None:
    m=mon.enc_set_exp(g.read(A,80),exp)
    for i,b in enumerate(m): g.w8(A+i,b)
g.w32(A+0x88,steps)
if os.environ.get('RW'):
    open('/tmp/dcfix/rw.txt','w').write('08A6E56C 08A6EBC4\n'); g.rwatch('/tmp/dcfix/rw.txt')
K={'A':'A','B':'B','u':'UP','d':'DOWN'}
for i,k in enumerate(keys):
    g.press(K[k]); g.run(80); g.shot('/tmp/dcfix/%s_%02d.png'%(tag,i))
if os.environ.get('RW'): print(g.rlog('/tmp/dcfix/%s_rlog.txt'%tag))
from PIL import Image
ims=[Image.open('/tmp/dcfix/%s_%02d.png'%(tag,i)).convert('RGB') for i in range(len(keys))]
W,H=ims[0].size; o=Image.new('RGB',(W*4,H*((len(ims)+3)//4)))
for i,im in enumerate(ims): o.paste(im,((i%4)*W,(i//4)*H))
o.save('/tmp/dcfix/%s_all.png'%tag)
b=g.read(sb,0x4000)
for i,d in mon.scan(b): print(hex(i),d['species'],d['exp'],struct.unpack_from('<I',b,i+0x88)[0])
P=0x2036130
for s in range(6):
    pm=g.read(P+100*s,100)
    if mon.valid(pm[:80]): d=mon.dec(pm); print('party',s,d['species'],d['exp'],'lv',pm[84])
print('money?')
