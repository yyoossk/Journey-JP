from f import *
import sys
v=sys.argv[1]
m=M('home2',(v,),'pop')
g=m.G[v]
wild(m,59,60); 
fs=[]
for k in range(140):
    g.run(6); f='%s/pop_%s_%03d.png'%(SH,v,k); g.shot(f); fs.append(f)
    if k%20==10: g.press('a',4,4)
W=Image.new('RGB',(240*10,48*14))
for i,f in enumerate(fs):
    W.paste(Image.open(f).crop((0,50,240,98)),((i%10)*240,(i//10)*48))
W.save('%s/pop_%s.png'%(SH,v))
