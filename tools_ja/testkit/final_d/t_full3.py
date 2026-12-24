from f import *
m=M('craft2a',('jp','e5'),'full3')
for t,g in m.G.items():
    s1=m.sb1(t); key=g.r16(s1+0x576)^5
    have=set(g.r16(s1+0x560+4*q) for q in range(220)); ids=[i for i in range(29,600) if i not in have and i!=28]
    k=0
    for slot in range(220):
        a=s1+0x560+4*slot
        if g.r16(a)==0:
            g.w16(a,ids[k]); g.w16(a+2,1^key); k+=1
    print(t,'filled',k,hex(key))
for t,g in m.G.items(): g.press('up',3,10); g.run(20)
m.keys('A W60 A W60 A W60 A W90')
m.keys('D W30 A W90 .')
for k in 'A A A A A A'.split(): m.keys(k+' W60 .')
m.flush('full3',cols=2)
