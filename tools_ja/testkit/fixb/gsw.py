import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness'); sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
from gba import GBA
from charmap import enc
rom='/tmp/fixb1.gba'
g=GBA(rom); g.load_state('/tmp/fixb/st/fb_gc1.jp.ss'); g.run(5)
BUF=0x0203FD00
for s in ['ピンボール:ニャース','スロットマシン','ア','ー',':',' ','ニャース','ピンボール']:
    b=enc(s)+b'\xff'
    for i,x in enumerate(b): g.w8(BUF+i,x)
    for font in (1,2):
        print(s,font,g.call(0x08275225,font,BUF,0))
