import os
import struct,sys,re,glob,os
sys.path.insert(0,os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'), 'tools_ja'))
from charmap import dec
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check_spk.py')).read().split('# trainer maps')[0])
d=open(os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'), 'roms', 'journey_v104.gba'),'rb').read()
EN={};JA={};FILE={}
for f in glob.glob(R+'/src/*.txt'):
    b=os.path.basename(f);E=parse(f);J=parse(R+'/ja/'+b) if os.path.exists(R+'/ja/'+b) else {}
    for a,e in E.items(): EN[int(a,16)]=e;JA[int(a,16)]=J.get(a);FILE[int(a,16)]=b
JPN={}
for fn in ('trainer_names_fr.txt',):
    for l in open(R+'/'+fn,encoding='utf-8'):
        l=l.rstrip('\n')
        if '=' in l and not l.startswith('#'): k,v=l.split('=',1);JPN[k]=v
def tname(t):
    p=0x58F68C+52*t; return dec(d[p:p+11].split(b'\xff')[0])
n=0;bad=0
for i in range(len(d)-20):
    if d[i]!=0x5C: continue
    tid=struct.unpack_from('<H',d,i+3)[0]
    if d[i+2]!=0 or not 0<tid<674: continue
    ptrs=[]
    for k in range(9):
        v=struct.unpack_from('<I',d,i+5+4*k)[0]
        if 0x08000000<=v<0x09000000 and (v-0x08000000) in EN: ptrs.append(v-0x08000000)
        elif v and k<2: break
    if not ptrs: continue
    en=tname(tid); jn=JPN.get(en,en)
    parts=en.split(' & ') if ' & ' in en else [en]
    jparts=jn.split('と',1) if ' & ' in en else [jn]
    for a in ptrs:
        n+=1
        es=re.findall(r'(?:^|\\p)([A-Z][A-Za-z.]{1,12}): ',EN[a]); js=re.findall(r'(?:^|\\p)([^『\\\s]{1,12})『',JA[a] or '')
        for x,y in zip(es,js):
            if x in parts and y!=jparts[parts.index(x)]:
                bad+=1;print('BAD',FILE[a],hex(a),hex(tid),en,jn,x,y)
        if len(parts)==2 and not es: print('NOPREFIX',FILE[a],hex(a),en)
print('checked',n,'bad',bad)
