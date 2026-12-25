"""F1・F2 の えらぶ窓（multichoice 0x73・0x84・0x83・0x8E・0x95）を 日本語版と 英語版 v1.0.5 で 写す
  JP_ROM=work/scratch/mcfix.gba FF_DIR=work/scratch/mcf python3 t_mcfix.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f import *
m = M('home', ('jp', 'e5'), 'mcx')
m.warp(38, 0, -1, -1, wid=0); m.keys('B B'); m.save('mcx0')
for i, x, y in ((0x73, 0, 0), (0x84, 0, 0), (0x83, 0, 0), (0x8E, 0, 0), (0x95, 0, 0)):
    m.load('mcx0')
    m.script(bytes([0x6f, x, y, i, 0x00]))
    m.run(40); m.shot('mcx_%02x' % i)
m.flush('mcxsheet', cols=2)
