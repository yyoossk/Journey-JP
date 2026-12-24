import sys; sys.path.insert(0,'/tmp/fixfb_w/lib'); from j import *
j=J('/tmp/fixfb_w/jp_tr8.ss'); print(j.loc(), j.ow())
o,w,b=j.events(); print(len(o),w,b[:3])
j.warp(43,7,5,5); print(j.loc()); j.shot('w1')
