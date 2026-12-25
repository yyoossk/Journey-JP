import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct; sys.path.insert(0,f'{JJP_TK}/fixfa'); from fa import *
g=G('jp','team'); g.run(300); g.keys('S D A w60 A w30 A w200')
for b in range(4):
    cnt=g.r16(0x4000008+2*b); sb=(cnt>>8)&0x1F; cb=(cnt>>2)&3
    sz=0x800*(1+((cnt>>14)&3 in (1,2))+ (3 if (cnt>>14)&3==3 else 0))
    m=g.rd(0x6000000+sb*0x800,0x1000)
    used=set(struct.unpack_from('<H',m,2*i)[0]&0x3FF for i in range(0x800))
    print(b,hex(cnt),'cb',cb,'sb',hex(sb), 'uses 166-16f:',[hex(x) for x in sorted(used) if 0x166<=x<=0x16f])
print('dispcnt',hex(g.r16(0x4000000)))
