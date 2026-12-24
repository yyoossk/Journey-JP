# #51 へそのいわの ルギア（36,38 の 10,15）・ホウオウ（36,37：9,12 を ふむ）が 出るか（たたかいの はじめの 画面まで）
from f import *
m = M('mewtwo', ('ke',), 'lugia')
m.warp(36, 38, 10, 16)
m.keys('U W20 A W400 . A W300 . W600 .')
m.flush('t51_lugia', 3); m.close()
m = M('mewtwo', ('ke',), 'hooh')
m.warp(36, 37, 9, 14)
m.keys('U W30 U W30 . U W30 . U W600 . W600 .')
m.flush('t51_hooh', 3); m.close()
