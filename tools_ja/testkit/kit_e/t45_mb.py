# #45 セキエイこうげんの ショップ：クリア前（マスターボール なし）／クリア後（マスターボール 10000円）／シルフの フラグだけ
#   mewtwo（play104_c の クリア後の ステート）から セキエイの ポケモンセンター（47,0）へ ワープして、店の人の スクリプトを 動かす
from f import *
import struct
cases = [('before', {}), ('clear', {0x82C: 1}), ('silph', {0x250: 1})]
for name, fl in cases:
    m = M('mewtwo', ('ke',), 'mb_' + name)
    m.setflag(0x82C, 0); m.setflag(0x250, 0)
    for f, v in fl.items(): m.setflag(f, v)
    m.warp(47, 0, 7, 6)
    m.script(b'\x05' + struct.pack('<I', 0x83C043C))
    m.keys('W60 A W60 A W90 .')            # 「いらっしゃいませ」→ かう
    m.keys('A W60 .')                      # 先頭の 品を えらぶ
    m.keys('B W30 B W30 B W60')
    m.flush('t45_' + name, 3)
    m.close()
