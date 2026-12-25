import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import re, struct, subprocess, sys
D=open(f'{JJP_SCR}/engl/dis.txt').read().splitlines()
rom=open(f'{JJP_ROOT}/roms/journey_v104.gba','rb').read()
ins={}; order=[]
for l in D:
    m=re.match(r'\s*([0-9a-f]+):\s+([0-9a-f ]+?)\s{2,}\t?(\S+)\s*(.*)',l)
    if not m: continue
    a=int(m.group(1),16); ins[a]=(m.group(3),m.group(4)); order.append(a)
idx={a:i for i,a in enumerate(order)}
def nxt(a): i=idx[a]; return order[i+1] if i+1<len(order) else None
def target(arg):
    m=re.match(r'0x([0-9a-f]+)',arg); return int(m.group(1),16) if m else None
def script_from(a,depth=0):
    for _ in range(6):
        if a not in ins or depth>4: return None
        op,arg=ins[a]
        m=re.match(r'r3, \[pc, #0x([0-9a-f]+)\]',arg)
        if op=='ldr' and m:
            lit=((a+4)&~3)+int(m.group(1),16)
            return struct.unpack_from('<I',rom,lit-0x08000000)[0]
        if op=='b': return script_from(target(arg),depth+1)
        a=nxt(a)
    return None
def const_of(f):
    o=f-0x08000000
    code=rom[o:o+24]
    for i in range(0,24,2):
        h=code[i]|code[i+1]<<8
        if h&0xF800==0x2800: return h&0xFF   # cmp rX,#imm
    return None
res=[]
for a in order:
    op,arg=ins[a]
    if op!='bl': continue
    f=target(arg); b=nxt(a)
    if b is None or ins[b]!=('cmp','r0, #0x1'): continue
    c=nxt(b); op2,arg2=ins[c]
    t=target(arg2)
    true=t if op2=='beq' else (nxt(c) if op2=='bne' else None)
    if true is None: continue
    s=script_from(true)
    res.append((hex(a),hex(f),const_of(f),hex(s) if s else None))
for r in res: print(r)
