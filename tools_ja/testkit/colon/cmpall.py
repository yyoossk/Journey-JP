import sys,os; sys.path.insert(0,'/tmp/colon/lib'); from j import *
t=sys.argv[1]
flows={'party':('/tmp/final_a/ss/team.jp.ss','start down a w90 a w60 a w90 right w40 right w40 right w40'),
 'card':('/tmp/final_a/ss/team.jp.ss','start up up a w90 a w60 right w60'),
 'b11':('/tmp/final_a/ss/b11.jp.ss','w30 a w60 b w30 down w30 a w60 b w30'),
 'yn':('/tmp/final_a/ss/team.jp.ss','SCRIPT'),
 'bag':('/tmp/final_a/ss/team.jp.ss','start down down a w60 right w30 right w30 a w30')}
for name,(st,seq) in flows.items():
    j=J(st); n=0
    if seq=='SCRIPT':
        j.script(bytes([0x6e,0x00,0x00,0x02])); j.run(40); j.shot('ca_%s_%s_00'%(t,name)); j.g.close(); continue
    for k in seq.split():
        if k.startswith('w'): j.run(int(k[1:])); continue
        j.press(k,30); j.shot('ca_%s_%s_%02d'%(t,name,n)); n+=1
    j.g.close()
