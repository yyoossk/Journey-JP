import sys, struct, os
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/testkit/kit_e')
from f import *
sp=int(sys.argv[1],16); name=sys.argv[2]; keys=sys.argv[3] if len(sys.argv)>3 else 'W120 . A W60 . A W60 .'
m = M('mewtwo', ('ke',), name)
m.script(b'\x25'+struct.pack('<H',sp)+b'\x27')
m.keys(keys)
m.flush(name, 3)
