import sys, struct, os
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/testkit/kit_e')
from f import *
m = M('mewtwo', ('ke',), 'ferry')
m.setvar(0x4076, 7); m.setflag(0x82C, 1)
m.warp(37, 5, 23, 32)
m.script(b'\x05' + struct.pack('<I', 0x8395762))
m.keys('W60 . A W60 . A W60 . A W60 . A W60 . A W60 . D W20 . D W20 . D W20 . D W20 . D W20 . D W20 .')
m.flush('ferry', 4)
