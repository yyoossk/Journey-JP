import sys; sys.path.insert(0,'/tmp/play104_a')
import nv
nv.ROMS['jp']='/tmp/fixw/cur.gba'
st=sys.argv[1]
for v in ('jp','en'):
    for k,(x,y) in enumerate(((16,13),(18,13))):
        g=nv.open_g(v,st); w,h,M=nv.layout(g)
        ok=nv.face_talk(g,x,y,w,h,M); g.run(40); print(v,k,ok)
        for j in range(5):
            g.shot('/tmp/fixw/apr/%s_%d_%d.png'%(v,k,j)); g.press('a',6,20); g.run(40)
        g.close()
