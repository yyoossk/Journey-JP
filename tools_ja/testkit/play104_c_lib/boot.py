import sys; sys.path.insert(0,'/tmp/play104_c/lib')
from d import *
sav=sys.argv[1]; tag=sys.argv[2]
D=Dual(sav=sav,tag=tag)
D.run(400)
for i in range(12):
    D.press('a'); D.run(60)
D.run(200)
fs=D.shot('boot_'+tag)
print(tag, D.loc())
D.save('/tmp/play104_c/ss/boot_'+tag)
D.close()
