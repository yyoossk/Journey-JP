"""STARTメニューの ポケトレ（DexNav）・トロフィーの 一覧（home から。cursor は ずかん から）"""
from f import *
m=M('home',('jp','e5'),'ft'); reenter(m)
m.run(300); m.keys('B B'); m.save('ft0')
# ポケトレ：ずかん から 下 4
m.keys('S W60 D W30 D W30 D W30 D W30 A W150 .')
for k in 'R W40 . R W40 . R W40 . L W40 . D W30 . D W30 . A W120 . E W60 . B W60 . B W60 .'.split(' '): m.keys(k)
m.flush('dexnav',2)
m.load('ft0')
m.keys('S W60 D W30 D W30 D W30 D W30 D W30 A W150 .')
for i in range(40): m.keys('D W25 .')
m.keys('A W60 . B W60 . R W40 . R W40 . L W40 .')
for i in range(10): m.keys('D W25 .')
m.flush('trophy',2)
