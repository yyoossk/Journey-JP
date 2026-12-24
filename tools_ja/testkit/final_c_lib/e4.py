from f import *
import sys
v=sys.argv[1]
m=M('home2',(v,),'e4'+v)
g=m.G[v]
def talk_fight(name, n=20):
    fs=[]
    for k in range(n):
        g.press('a',8,20); g.run(40)
        f='%s/e4_%s_%s_t%02d.png'%(SH,v,name,k); g.shot(f); fs.append(f)
        if not m.in_ow(v):
            g.run(150)
            fs+=battle_loop(m,v,'e4_%s_%s'%(v,name),maxp=400,every=2)
            # post-battle talk
            for j in range(12):
                g.press('a',8,20); g.run(40)
                f='%s/e4_%s_%s_p%02d.png'%(SH,v,name,j); g.shot(f); fs.append(f)
            break
    return fs
allf=[]
for name,num,x,y in (('lorelei',75,6,6),('bruno',76,6,6),('agatha',77,6,6),('lance',78,6,9)):
    # healer first
    m.warp(35,num,5,4,wait=150); g.press('up',3,10); g.run(5)
    hf=[]
    for k in range(8):
        g.press('a',8,20); g.run(40); f='%s/e4_%s_%s_h%02d.png'%(SH,v,name,k); g.shot(f); hf.append(f)
    for k in range(4): g.press('b',8,20); g.run(30)
    m.warp(35,num,x,y,wait=150); g.press('up',3,10); g.run(5)
    fs=hf+talk_fight(name)
    sheet([[f] for f in fs],SH+'/e4_%s_%s.png'%(v,name),cols=6)
    m.save('after_'+name)
    print(name,len(fs),flush=True)
