# tg.py map ti [ti...] -> pair sheet of target frames
import sys,glob,os
sys.path.insert(0,'/tmp/final_d/lib')
from f import sheet
name=sys.argv[1]; out='/tmp/final_d/shots/T_%s_%s.png'%(name,'_'.join(sys.argv[2:]))
rows=[]
for ti in sys.argv[2:]:
    ti=int(ti)
    J=sorted(glob.glob('/tmp/final_d/shots/%s_%02d_jp_[0-9][0-9].png'%(name,ti)))+sorted(glob.glob('/tmp/final_d/shots/%s_%02d_bt_jp_*.png'%(name,ti)))
    E=sorted(glob.glob('/tmp/final_d/shots/%s_%02d_e5_[0-9][0-9].png'%(name,ti)))+sorted(glob.glob('/tmp/final_d/shots/%s_%02d_bt_e5_*.png'%(name,ti)))
    for k in range(min(max(len(J),len(E)),16)):
        rows.append([J[k] if k<len(J) else None, E[k] if k<len(E) else None])
sheet(rows,out,cols=4); print(out,len(rows))
