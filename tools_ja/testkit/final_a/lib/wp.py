import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from fa import *; from scr import *
st,new,grp,num=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
wid=int(sys.argv[5]) if len(sys.argv)>5 else 0
x=int(sys.argv[6]) if len(sys.argv)>6 else 0; y=int(sys.argv[7]) if len(sys.argv)>7 else 0
g=G('jp',st)
run_script(g,bytes([0x39,grp,num,wid])+struct.pack('<hh',x,y),3)
g.run(300); g.sh(new); g.st(new)
sb=g.r32(0x30054dc); print(new,g.rd(sb,6).hex())
