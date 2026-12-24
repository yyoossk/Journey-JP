from fb import *
import sys
def mk():
    d=Duo('fb_gc3')
    for f in range(0x820,0x828):
        for g in d.G:
            a=g.r32(SBP)+0x1270+f//8; g.w8(a, g.r8(a)|(1<<(f%8)))
    return d
def talk(d, goal, face, tag, keys, wait=60):
    print(tag, d.walkto(goal), d.pos(0), d.pos(1)); d.face(face)
    for k,key in enumerate(keys):
        d.press(key,1,wait); d.snap('%s_%02d'%(tag,k))
w=sys.argv[1]; d=mk()
if w=='rou': talk(d,(25,20),'up','ro2',['a','a','a','a','a','a','a','a','b','a','b','a','b','a','a','a','a','a','a','a'],70)
if w=='drop': talk(d,(13,12),'up','dr2',['a','a','a','a','a','a','a','a'])
if w=='slot': talk(d,(7,19),'up','sl2',['a','a','a','b','b','a','b','a','b','a','b','b']) if False else None
if w=='slot2':
    print(approach(d,7,18,'up'), d.pos(1))
    for k,key in enumerate(['a','a','a','a','b','a','b','a','b','b','a','b']):
        d.press(key,1,60); d.snap('sl2_%02d'%k)
if w=='slothelp':
    print(approach(d,7,18,'up'), d.pos(1))
    for k,key in enumerate(['a','a','select','a','a','a','a','a','a']):
        d.press(key,1,60); d.snap('sh_%02d'%k)
if w=='expl':
    talk(d,(16,18),'up','ex2',['a','a','a','down','down','a','a','a'])
