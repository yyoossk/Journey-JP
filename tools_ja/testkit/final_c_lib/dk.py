# python3 dk.py in out "keys" name   (state work/scratch/final_c/ss/<in>_{jp,en}.ss, sav work/scratch/final_c/sav/{jp,en}.sav)
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,subprocess
from PIL import Image
J=f'{JJP_SCR}/jpfinal1.gba'; E=f'{JJP_ROOT}/roms/journey_v105.gba'
i,o,keys,name=sys.argv[1:5]
ps=[]
for t,rom in (('jp',J),('en',E)):
    ps.append(subprocess.Popen(['python3',f'{JJP_TK}/final_c_lib/k.py',rom,f'{JJP_SCR}/final_c/sav/%s.sav'%t,f'{JJP_SCR}/final_c/ss/%s_%s.ss'%(i,t),f'{JJP_SCR}/final_c/ss/%s_%s.ss'%(o,t),keys,f'{JJP_SCR}/final_c/shots/%s_%s'%(name,t)],stdout=subprocess.PIPE,text=True))
print([p.communicate()[0].strip() for p in ps])
import glob,os
fs=sorted(glob.glob(f'{JJP_SCR}/final_c/shots/%s_jp_*.png'%name))+[f'{JJP_SCR}/final_c/shots/%s_jp.png'%name]
w=Image.new('RGB',(488*2,164*((len(fs)+1)//2)),(80,80,80))
for k,f in enumerate(fs):
    x,y=(k%2)*488,(k//2)*164
    w.paste(Image.open(f),(x,y)); w.paste(Image.open(f.replace('_jp','_en')),(x+244,y))
w.save(f'{JJP_SCR}/final_c/shots/%s.png'%name)
