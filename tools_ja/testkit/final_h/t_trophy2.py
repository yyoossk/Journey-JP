"""トロフィーの 一覧の 下の方（41〜47 番め）"""
from f import *
m=M('ft0',('jp','e5'),'tr2')
m.keys('S W60 D W30 D W30 D W30 D W30 D W30 A W150')
for i in range(40): m.keys('D W20')
for i in range(8): m.keys('D W25 .')
m.flush('trophy2',2)
