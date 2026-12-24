import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
from charmap import enc,decj
d=open('/home/claude/Journey-JP/roms/fr_jp_rev1.gba','rb').read()
seen=set()
for kw in sys.argv[1:]:
    b=enc(kw); i=-1; n=0
    while n<12:
        i=d.find(b,i+1)
        if i<0: break
        s=d.rfind(b'\xff',0,i)+1; e=d.index(b'\xff',i)
        if s in seen: continue
        seen.add(s)
        t=decj(d[s:e])
        if e-s<700: print(kw,'|',t.replace('\\n',' ').replace('\\p',' / ').replace('\\l',' ')); n+=1
