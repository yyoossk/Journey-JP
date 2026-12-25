import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import struct,sys,re
d=open('roms/journey_v104.gba','rb').read()
u=lambda a: struct.unpack_from('<I',d,a)[0]
cands=[int(l.split()[0],16) for l in open(f'{JJP_SCR}/colon/untr3.txt') if l.startswith('0x')]
# real start: skip leading 0x00
starts={}
for c in cands:
    s=c
    while d[s]==0: s+=1
    starts[c]=s
lits={}
for a in range(0,0x400000,2):
    h=d[a]|d[a+1]<<8
    if (h&0xF800)!=0x4800: continue
    la=((a+4)&~3)+4*(h&0xFF)
    v=u(la)
    if 0x08FA0000<=v<0x08FB8000: lits.setdefault(v-0x08000000,[]).append(a)
keys=sorted(lits)
import bisect
for c,s in starts.items():
    hits=[]
    for t in {c,s}:
        i=bisect.bisect_right(keys,t)
        for k in keys[max(0,i-30):i]:
            diff=t-k
            if not (0<diff<0x400): continue
            for a in lits[k]:
                for b in range(a-0x100,a+0x200,2):
                    if b<0: continue
                    ins=d[b]|d[b+1]<<8
                    if diff<=0xFF and ((ins&0xF800) in (0x3000,0x2000)) and (ins&0xFF)==diff: hits.append((hex(k),hex(a),hex(b),hex(ins)))
                    if diff<=7 and (ins&0xFE00)==0x1C00 and ((ins>>6)&7)==diff: hits.append((hex(k),hex(a),hex(b),'imm3'))
    if hits: print(hex(s),hits[:3],len(hits))
