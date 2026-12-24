import sys; sys.path.insert(0,'/tmp/fixfb_w/lib'); from j import *
from PIL import Image
j=J('/tmp/fixfb_w/coin.ss',out='/tmp/fixfb_w/ft')
additem(j,14,5); j.run(30)
def px(): f=j.shot('_px'); return Image.open(f).convert('RGB').getpixel((60,90))
for k in range(10):
    j.press('start',60); p=px(); print(k,p)
    if p[0]>150 and p[1]<80: break
j.press('down',30); j.shot('bg0'); j.press('a',150); j.shot('bg1')
fs=[]
for k in range(6):
    j.press('right',50); fs.append(j.shot('bgp%d'%k))
sheet(fs,'/tmp/fixfb_w/ft/_bgp.png')
j.save('/tmp/fixfb_w/bagopen.ss')
