import sys; sys.path.insert(0,'/tmp/fixfb_w/lib'); from j import *
from PIL import Image
st,name=sys.argv[1:3]; items=list(map(int,sys.argv[3].split(','))); steps=sys.argv[4] if len(sys.argv)>4 else ''
j=J(st,out='/tmp/fixfb_w/ft')
for it in items: additem(j,it,3)
j.run(30)
def px(): f=j.shot('_px'); return Image.open(f).convert('RGB').getpixel((60,90))
for k in range(10):
    j.press('start',60); p=px()
    if p[0]>150 and p[1]<80: break
j.press('down',30); j.press('a',150)
for k in range(5): j.press('right',50)   # しんか・すがた
fs=[j.shot(name+'_0')]
for i,t in enumerate(steps.split()):
    if t.startswith('w'): j.run(int(t[1:])); continue
    j.press({'a':'a','b':'b','d':'down','u':'up','r':'right','l':'left'}[t],50); fs.append(j.shot('%s_%d'%(name,i+1)))
sheet(fs,'/tmp/fixfb_w/ft/_%s.png'%name)
