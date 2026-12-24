# #52 タマムシデパート 2F の わざマシンの 店の人：クリア前／クリア後 で「ぶつり」「とくしゅ」「へんか」の 品
#   はじめの ページと、下を おしつづけた 終わりの ページを 写す
from f import *
import struct, sys
for name, clear in (('before', 0), ('clear', 1)):
    for k, label in enumerate(('phys', 'spec', 'stat')):
        m = M('mewtwo', ('ke',), 'tm_%s_%s' % (name, label))
        m.setflag(0x82C, clear)
        m.warp(44, 1, 2, 6)
        m.script(b'\x05' + struct.pack('<I', 0x83B33F9))
        m.keys('W60 A W40' + ' D' * k + ' A W60 A W90 .')
        m.keys('D*6 W10 .')
        m.keys('HD600 W20 .')
        m.flush('t52_%s_%s' % (name, label), 3)
        m.close()
