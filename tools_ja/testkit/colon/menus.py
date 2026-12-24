import sys,os; sys.path.insert(0,'/tmp/colon/lib'); from j import *
j=J('/tmp/final_a/ss/team.jp.ss')
j.g.rwatch('/tmp/colon/rw_all.txt')
seq=sys.argv[1].split()
for i,k in enumerate(seq):
    if k.startswith('w'): j.run(int(k[1:])); continue
    j.press(k,40)
    j.shot('m_%02d'%i)
n=j.g.rlog('/tmp/colon/rl_%s.txt'%sys.argv[2]); print('reads',n)
