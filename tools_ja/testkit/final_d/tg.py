# tg.py map ti [ti...] -> pair sheet of target frames
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,glob,os
sys.path.insert(0,f'{JJP_TK}/final_d')
from f import sheet
name=sys.argv[1]; out=f'{JJP_SCR}/final_d/shots/T_%s_%s.png'%(name,'_'.join(sys.argv[2:]))
rows=[]
for ti in sys.argv[2:]:
    ti=int(ti)
    J=sorted(glob.glob(f'{JJP_SCR}/final_d/shots/%s_%02d_jp_[0-9][0-9].png'%(name,ti)))+sorted(glob.glob(f'{JJP_SCR}/final_d/shots/%s_%02d_bt_jp_*.png'%(name,ti)))
    E=sorted(glob.glob(f'{JJP_SCR}/final_d/shots/%s_%02d_e5_[0-9][0-9].png'%(name,ti)))+sorted(glob.glob(f'{JJP_SCR}/final_d/shots/%s_%02d_bt_e5_*.png'%(name,ti)))
    for k in range(min(max(len(J),len(E)),16)):
        rows.append([J[k] if k<len(J) else None, E[k] if k<len(E) else None])
sheet(rows,out,cols=4); print(out,len(rows))
