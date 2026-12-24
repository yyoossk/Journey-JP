from duo import *
d=Duo('gc3'); d.tagp='gc4'
def play(x,y,name,n=14):
    ok=approach(d,x,y,'up'); print(name, ok, d.pos(0), d.pos(1), flush=True)
    if not ok: return
    for k in range(n):
        d.press('a',1,70); d.snap('%s_%02d'%(name,k))
        if k>1 and d.ow(0) and d.ow(1): break
    for k in range(14):
        if d.ow(0) and d.ow(1): break
        d.press('b',1,60); d.snap('%s_q%02d'%(name,k))
        if not (d.ow(0) and d.ow(1)): d.press('a',1,50); d.snap('%s_r%02d'%(name,k))
for (x,y,nm) in ((21,13,'g_tab'),(21,19,'g_vf'),(25,19,'g_bj'),(3,10,'g_pin'),(13,11,'g_drop'),(4,4,'g_x4'),(14,4,'g_x14'),(17,17,'g_x17'),(21,8,'g_x21')):
    play(x,y,nm)
d.save('gc4')
