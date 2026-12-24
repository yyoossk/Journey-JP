# python3 dk.py in out "keys" name   (state /tmp/final_c/ss/<in>_{jp,en}.ss, sav /tmp/final_c/sav/{jp,en}.sav)
import sys,subprocess
from PIL import Image
J='/tmp/jpfinal1.gba'; E='/home/claude/Journey-JP/roms/journey_v105.gba'
i,o,keys,name=sys.argv[1:5]
ps=[]
for t,rom in (('jp',J),('en',E)):
    ps.append(subprocess.Popen(['python3','/tmp/final_c/lib/k.py',rom,'/tmp/final_c/sav/%s.sav'%t,'/tmp/final_c/ss/%s_%s.ss'%(i,t),'/tmp/final_c/ss/%s_%s.ss'%(o,t),keys,'/tmp/final_c/shots/%s_%s'%(name,t)],stdout=subprocess.PIPE,text=True))
print([p.communicate()[0].strip() for p in ps])
import glob,os
fs=sorted(glob.glob('/tmp/final_c/shots/%s_jp_*.png'%name))+['/tmp/final_c/shots/%s_jp.png'%name]
w=Image.new('RGB',(488*2,164*((len(fs)+1)//2)),(80,80,80))
for k,f in enumerate(fs):
    x,y=(k%2)*488,(k//2)*164
    w.paste(Image.open(f),(x,y)); w.paste(Image.open(f.replace('_jp','_en')),(x+244,y))
w.save('/tmp/final_c/shots/%s.png'%name)
