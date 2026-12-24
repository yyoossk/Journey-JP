import sys; sys.path.insert(0,'/tmp/fixfa'); from fa import *
# usage: seq.py name state "keys|keys|keys"  -> shots name00.. for each segment, both versions
name,state,segs=sys.argv[1],sys.argv[2],sys.argv[3].split('|')
vs=sys.argv[4].split(',') if len(sys.argv)>4 else ['jp','en']
fs=[]
for i,sg in enumerate(segs):
    for v in vs: pass
gs={v:G(v,state) for v in vs}
for v,g in gs.items(): g.run(300)
for i,sg in enumerate(segs):
    for v,g in gs.items():
        g.keys(sg); g.run(40); fs.append(g.sh('%s%02d'%(name,i)))
big(fs,'/tmp/fixfa/_%s.png'%name,len(vs),2 if len(segs)<4 else 1)
