import sys,os; sys.path.insert(0,'/tmp/colon/lib'); from j import *
open('/tmp/colon/rwq.txt','w').write('08F85800 08F85B10\n')
for name,seq in [('sel',['select']),('l',['start','l']),('r',['start','r']),('sel2',['start','select'])]:
    j=J('/tmp/final_a/ss/team.jp.ss'); j.g.rwatch('/tmp/colon/rwq.txt')
    for k in seq: j.press(k,90)
    j.run(60); j.shot('q_'+name)
    print(name,j.g.rlog('/tmp/colon/rlq.txt')); j.g.close()
