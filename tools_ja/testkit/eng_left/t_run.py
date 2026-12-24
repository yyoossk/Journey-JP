import sys, struct, os
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/testkit/kit_e')
from f import *
scr=int(sys.argv[1],16); name=sys.argv[2]; keys=sys.argv[3] if len(sys.argv)>3 else 'W90 . A W60 . A W60 . A W60 .'
m = M(os.environ.get('ST','mewtwo'), ('ke',), name)
pre=bytes.fromhex(os.environ.get('PRE',''))
m.script(pre+b'\x04'+struct.pack('<I',0x08000000+scr))
m.keys(keys)
m.flush(name, 4)
