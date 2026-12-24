from fb import *
import sys
d=Duo('fb_gc1')
def talk(goal, face, tag, keys):
    d.load('fb_gc1')
    print(tag, d.walkto(goal), d.pos(0), d.pos(1)); d.face(face)
    for k,key in enumerate(keys):
        d.press(key,1,60); d.snap('%s_%02d'%(tag,k))
which=sys.argv[1]
if which=='expl': talk((16,18),'up','ex',['a','a','a','a'])
if which=='coin': talk((14,18),'up','cn',['a','a','a'])
if which=='prize': talk((13,13),'down','pzv',['a','a','a','a','b','b','down','a','a'])
if which=='rou': talk((25,20),'up','ro',['a','a','a','a','a','a','a','a','a','a','a','a','a','a'])
if which=='drop': talk((13,12),'up','dr',['a','a','a','a','a','a'])
if which=='react': talk((17,18),'up','rc',['a','a','a','a','a','a','a','a','a','a','a','a','a','a','a','a','a','a','a','a'])
