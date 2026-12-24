import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *
# usage: tour.py ver state prefix "keys with . for shot"
v,st,pre,seq=sys.argv[1:5]; g=G(v,st); n=0
for t in seq.split():
    if t=='.': g.sh('%s%02d'%(pre,n)); n+=1; continue
    if t.startswith('save:'): g.st(t[5:]); continue
    g.keys(t,int(sys.argv[5]) if len(sys.argv)>5 else 40)
print(v,n)
