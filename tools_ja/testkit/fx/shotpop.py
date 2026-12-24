import sys,struct; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
from PIL import Image
rom=sys.argv[1]; out=sys.argv[2]
ims=[]
for st,n in (('ss_e4a_16',40),('ss_e4a_18',40)):
    for r,s in (('/home/claude/Journey-JP/roms/journey_v104.gba',st+'.en.ss'),(rom,st+'.jp.ss')):
        g=GBA(r); g.load_state(s); g.run(n); f='/tmp/fx/_%s_%d.png'%(st,len(ims)); g.shot(f); g.close(); ims.append(f)
im=Image.new('RGB',(484,324),(60,60,60))
for i,f in enumerate(ims): im.paste(Image.open(f),((i%2)*244,(i//2)*164))
im.resize((968,648),Image.NEAREST).save(out)
