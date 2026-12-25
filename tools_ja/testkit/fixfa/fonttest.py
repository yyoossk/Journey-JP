import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct,re; sys.path.insert(0,f'{JJP_TK}/fixfa'); sys.path.insert(0,f'{JJP_ROOT}/tools_ja'); import fa
from fa import *
from charmap import enc
base=open(f'{JJP_SCR}/fixfa.gba','rb').read()
fs=[]
for f in [int(x) for x in sys.argv[1].split(',')]:
    d=bytearray(base); assert d[0x26C5F0:0x26C5F2]==b'\x0c\x21'; d[0x26C5F0]=f
    p=f'{JJP_SCR}/fixfa/ft%d.gba'%f; open(p,'wb').write(d)
    fa.ROMS['jp']=p
    g=G('jp','team'); g.run(300)
    ram=g.rd(0x2020000,0x30000)
    for m in re.finditer(re.escape(enc("ミュウツー")+b"\xff"),ram):
        a=0x2020000+m.start()
        for i,b in enumerate(enc('アイウエオカキクケコ')): g.w8(a+i,b)
    g.keys('S D A w60 A w30 A w200'); fs.append(g.sh('ft%d'%f)); g.close()
big(fs,f'{JJP_SCR}/fixfa/_ft.png',2,2)
