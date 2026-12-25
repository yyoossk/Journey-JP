import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/fixfb_w/lib'); from j import *
from PIL import Image
st,name=sys.argv[1:3]; items=list(map(int,sys.argv[3].split(','))); steps=sys.argv[4] if len(sys.argv)>4 else ''
j=J(st,out=f'{JJP_SCR}/fixfb_w/ft')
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
sheet(fs,f'{JJP_SCR}/fixfb_w/ft/_%s.png'%name)
