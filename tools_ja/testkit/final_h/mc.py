"""ROM=<rom> python3 mc.py TAG FROM TO : multichoice を FROM..TO-1（16進）まで 1 つずつ開いて 画面を work/scratch/final_h/mc に（colon/mc.py の出力先かえ）"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,os; sys.path.insert(0,f'{JJP_TK}/colon/lib'); from j import *
tag=sys.argv[1]; ids=range(int(sys.argv[2],16),int(sys.argv[3],16))
OUT=f'{JJP_SCR}/final_h/mc'
j=J(f'{JJP_SCR}/final_a/ss/team.jp.ss',out=OUT); j.save(OUT+'/_mc0_%s.ss'%tag)
for i in ids:
    j.load(OUT+'/_mc0_%s.ss'%tag)
    j.script(bytes([0x6f,0x00,0x00,i,0x00,0x02]))
    j.run(40); j.shot('mc_%s_%02x'%(tag,i))
