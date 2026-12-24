from f import *
m=M('ngs',('jp','e5'),'ngt')
def isred(f):
    im=Image.open(f).convert('RGB').crop((20,20,100,100))
    return sum(1 for p in im.getdata() if p==(189,57,66))>20
for t,g in m.G.items():
    for i in range(10):
        f='/tmp/final_c/_red_%s.png'%t; g.shot(f)
        if isred(f): break
        g.press('a',6,20); g.run(40)
    print(t,'red',i)
m.keys('D*4 A*6 W30')
m.keys('S A*12'); m.keys('S A*30'); m.keys('B*3 S A*30 W60 .')
print({t:hex(m.cb2(t)) for t in m.G})
m.flush('ngt',2); m.save('ngt')
