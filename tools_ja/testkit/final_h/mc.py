"""ROM=<rom> python3 mc.py TAG FROM TO : multichoice を FROM..TO-1（16進）まで 1 つずつ開いて 画面を /tmp/final_h/mc に（colon/mc.py の出力先かえ）"""
import sys,os; sys.path.insert(0,'/tmp/colon/lib'); from j import *
tag=sys.argv[1]; ids=range(int(sys.argv[2],16),int(sys.argv[3],16))
OUT='/tmp/final_h/mc'
j=J('/tmp/final_a/ss/team.jp.ss',out=OUT); j.save(OUT+'/_mc0_%s.ss'%tag)
for i in ids:
    j.load(OUT+'/_mc0_%s.ss'%tag)
    j.script(bytes([0x6f,0x00,0x00,i,0x00,0x02]))
    j.run(40); j.shot('mc_%s_%02x'%(tag,i))
