import re
for f,end in (('journey_v104.gba',0x1FF03DC),('journey_v105.gba',0x1F2E4A8)):
    d=open('/home/claude/Journey-JP/roms/'+f,'rb').read()[:end]
    for th in (64,256,1024,4096):
        t=sum(m.end()-m.start() for m in re.finditer(rb'\x00{%d,}'%th,d))
        t2=sum(m.end()-m.start() for m in re.finditer(rb'\xff{%d,}'%th,d))
        print(f,th,t,t2)
