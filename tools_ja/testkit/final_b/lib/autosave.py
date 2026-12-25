import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/final_b/lib'); from j import *
j=J(f'{JJP_SCR}/final_b/jp_t4.ss',out=f'{JJP_SCR}/final_b/ft')
j.warp(37,6,35,21,200); j.setvar(0x4020,30000)
n=0; fs=[]
for it in range(1200):
    j.step('left' if (it//6)%2==0 else 'right'); n+=1
    if not j.ow():
        for k in range(30):
            fs.append(j.shot('as_%02d'%k)); j.run(10)
        j.save(f'{JJP_SCR}/final_b/ft/as.ss'); print('stuck at step',it); break
sheet(fs,f'{JJP_SCR}/final_b/ft/_as.png')
