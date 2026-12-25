import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,os;sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
rom,t,st=sys.argv[1],sys.argv[2],sys.argv[3]
g=GBA(rom); g.load_state(st)
g.press('A'); g.run(120); g.shot(f'{JJP_SCR}/jpb/f%s_00.png'%t)
g.save_state(f'{JJP_SCR}/jpb/f%s_menu.ss'%t)
seq=['right','A','wait','wait','A','wait','wait','right','A','wait','wait','A','wait','wait']
for i,k in enumerate(seq):
    if k!='wait': g.press(k)
    g.run(60); g.shot(f'{JJP_SCR}/jpb/f%s_%02d.png'%(t,i+1))
