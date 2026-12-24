import sys,struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA('/tmp/colon/base.gba'); g.load_state('/tmp/final_a/ss/team.jp.ss'); g.run(10)
sb=g.r32(0x30054DC); print(hex(sb), g.read(sb,0x20).hex(' '))
print(hex(g.r32(0x2000074)))
