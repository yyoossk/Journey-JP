from f import *
m=M('bt3',('e5',),'bt4')
g=m.G['e5']
def p(k,w=60): g.press(k,8,30); g.run(w); m.shot()
p('a'); p('start'); p('a',200)
for i in range(8): g.run(80); m.shot()
m.flush('bt4',3)
