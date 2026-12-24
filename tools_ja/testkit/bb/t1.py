import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1]); g.load_state('/tmp/play104_c/ss/r19b.jp.ss')
EP=0x02036388
for i in range(6):
    print('enemy',i,g.call(0x081EC9AD,EP+100*i,18).split()[0], g.call(0x081EC9AD,EP+100*i,10).split()[0])
for i in range(6):
    print('player',i,g.call(0x081EC9AD,0x02036130+100*i,18).split()[0])
