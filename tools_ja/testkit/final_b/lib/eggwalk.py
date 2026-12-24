import sys; sys.path.insert(0,'/tmp/final_b/lib'); from j import *
j=J('/tmp/final_b/ft/dc4.ss'); j.setvar(0x4020,30000)
for it in range(4000):
    j.step('left' if (it//4)%2 else 'right')
    if not j.ow():
        for k in range(20):
            j.press('a',40)
            if j.ow(): break
    if it%500==499:
        j.save('/tmp/final_b/ft/egg_w.ss'); print(it,flush=True)
j.walkto((40,28)); j.face('up'); fs=[]
for i in range(14): j.press('a',50); fs.append(j.shot('egg_%02d'%i))
sheet(fs,'/tmp/final_b/s/_egg.png'); j.save('/tmp/final_b/ft/egg.ss')
