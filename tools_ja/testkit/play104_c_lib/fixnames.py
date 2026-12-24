# EN の state のてもちの名前を英語の種族名に（ROM の種族表から）
import sys, re; sys.path.insert(0,'/tmp/play104_c/lib'); sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
from d import *; from party import *
import charmap
d=open(EN,'rb').read()
def find_info():
    b=charmap.enc('Bulbasaur',jp=False)+b'\xff'
    i=d.find(b'\x00'+b)  # unknown alignment
    hits=[m.start() for m in re.finditer(re.escape(b),d)]
    for h in hits:
        iv=h+0x108
        if d[iv:iv+7]==charmap.enc('Ivysaur',jp=False): return h-0x2C-0x108
    raise SystemExit('no info %s'%hits)
INFO=find_info()
def name(sp): return d[INFO+0x108*sp+0x2C:INFO+0x108*sp+0x2C+13].split(b'\xff')[0][:10]
if __name__=='__main__':
    print(hex(INFO), name(150))
    g=GBA(EN); g.load_state(sys.argv[1])
    p=g.read(PARTY,600,tmp='/tmp/play104_c/_fx.bin')
    for i in range(6):
        sp,_=decode(p[100*i:100*i+100])
        if not sp: continue
        n=(name(sp)+b'\xff'*10)[:10]
        for k,c in enumerate(n): g.w8(PARTY+100*i+8+k,c)
        g.w8(PARTY+100*i+0x12,2)
    g.save_state(sys.argv[2] if len(sys.argv)>2 else sys.argv[1])
