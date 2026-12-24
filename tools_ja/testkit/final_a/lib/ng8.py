import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *
g=G('e4','ng7')
for i in range(60): g.pk('a',1,50)
g.run(400); g.sh('ng8'); print(hex(g.r32(0x3006a1c))); g.st('ng8')
