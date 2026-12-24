import sys,struct; sys.path.insert(0,'/tmp/final_b/lib'); from j import *
st,out,sp,lv=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
j=J(st); additem(j,14,10); j.run(200); j.g.w8(0x203611C,5)
j.script(bytes([0xB6])+struct.pack('<HBHHBH',sp,lv,0,0,0,0)+bytes([0xB7,0x02])); j.run(400); j.save(out)
j.shot('wild0')
