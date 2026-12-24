import sys,struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA('/tmp/fx2.gba')
g.load_state('/tmp/fxscan/menu.ss')
m=g.read(0x02010000,0x8000)
i=m.find(bytes.fromhex('04006eac'))
print(hex(0x02010000+i))
# print regions of nonzero-key pattern: list runs of '0000 64ac'
o=0
while o<len(m)-4:
    if m[o:o+4]==bytes.fromhex('000064ac'):
        st=o
        while m[o:o+4]==bytes.fromhex('000064ac'): o+=4
        print('empty run',hex(0x02010000+st),hex(0x02010000+o),(o-st)//4)
    else: o+=4
g.close()
