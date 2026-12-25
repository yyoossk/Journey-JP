import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/play104_c_lib'); sys.path.insert(0,f'{JJP_TK}/v104')
from d import *
import tele, collections
g=GBA(EN); g.load_state(f'{JJP_SCR}/play104_c/ss/boot_t.en.ss')
for _ in range(6): g.press('b'); g.run(30)
sb=g.r32(SBP); print(hex(sb))
g.watch(sb, sb+0x4000)
tele.tele(g,47,0,4,5)
g.wlog(f'{JJP_SCR}/play104_c/fw.log')
c=collections.Counter()
for l in open(f'{JJP_SCR}/play104_c/fw.log'):
    p=l.split(); c[p[0]]+=1
print(c.most_common(30))
g.save_state(f'{JJP_SCR}/play104_c/ss/ip_en.ss'); g.shot(f'{JJP_SCR}/play104_c/shots/ip_en.png')
