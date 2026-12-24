import sys; sys.path.insert(0,'/tmp/fixfb_w/lib'); from j import *
from PIL import Image
j=J('/tmp/fixfb_w/bagopen.ss',out='/tmp/fixfb_w/ft')
for k in range(4): j.press('left',50)
j.press('down',40); f=j.shot('lux')
Image.open(f).resize((480,320),Image.NEAREST).save('/tmp/fixfb_w/lux_zoom.png')
