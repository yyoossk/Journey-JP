import sys; sys.path.insert(0,'/tmp/fixfb_w/lib'); from j import *
j=J('/tmp/fixfb_w/jp_t4.ss',out='/tmp/fixfb_w/ft')
j.warp(37,6,35,21,200); j.setvar(0x4020,30000)
n=0; fs=[]
for it in range(1200):
    j.step('left' if (it//6)%2==0 else 'right'); n+=1
    if not j.ow():
        for k in range(30):
            fs.append(j.shot('as_%02d'%k)); j.run(10)
        j.save('/tmp/fixfb_w/ft/as.ss'); print('stuck at step',it); break
sheet(fs,'/tmp/fixfb_w/ft/_as.png')
