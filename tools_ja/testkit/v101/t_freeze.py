"""v1.0.1 の 確かめ：L・R で てもち・バッグを 開いて とじた あと、人と つれあるきの 足ぶみの コマが
STARTメニューから とじた ときと 同じだけ 変わるか。 python3 t_freeze.py ROM"""
import os
ROOT=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..'))
W=(os.environ.get('JJP_SCR') or ROOT+'/work/scratch')+'/'
import sys
sys.path.insert(0,ROOT+'/tools_ja/harness')
from gba import GBA
ROM=sys.argv[1]
OE=0x200495C;SP=0x2039FF0
g=GBA(ROM,sav='/tmp/fz.sav')
d=g.read(OE,0x40)
def objs():
    r=[]
    import struct
    b=g.read(OE,0x24*20)
    return b
def cnt(n=1200):
    fr={}
    pos={}
    last={}
    ch={}
    for k in range(n//4):
        b=objs()
        for i in range(16):
            e=b[i*0x24:i*0x24+0x24]
            if e[0]&1:
                x=g.read(SP+0x44*e[0x23],0x44) if e[0x23]<64 else b'\0'*0x44
                v=(x[0x2A],x[0x2B]);fr.setdefault(i,set()).add(v)
                if last.get(i)!=v:ch[i]=ch.get(i,0)+1
                last[i]=v
        g.run(4)
    return ch
for f,mvs in(('kitf/ss/bt_lobby_jp.ss',()),('blogcap/home_clean.ss',('down','down','left','left')),('kitf/ss/rpng5_jp.ss',('down','down','down')),('kitf/ss/combo_on_jp.ss',('down','down'))):
    r={}
    for k in('l','r','start'):
        g.load_state(W+f);g.w8(g.r32(0x30054D8)+0x13,0);g.run(40)
        for m in mvs:g.hold(m);g.run(20);g.hold('none');g.run(10)
        g.run(60)
        if k=='l':r['前']=cnt()
        g.press(k,6,6);g.run(120);g.press('b',6,6);g.run(180);r[k]=cnt()
    print(f,r)
