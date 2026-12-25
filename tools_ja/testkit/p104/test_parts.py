import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os, struct
sys.path.insert(0, f'{JJP_ROOT}/tools_ja')
os.environ.pop('DEBUG_TP', None)
import build as B
from charmap import enc, dec
r = B.Rom(open(B.SRC, 'rb').read())
B.free_trainer_slide_table(r)
B.patch_japanese_font(r)
print('font ok, code', hex(r.code))
class FT:
    def __init__(s, r): s.r=r; s.pos=B.DATA_BASE
    def alloc(s, b):
        b=b+b'\xff'; o=s.pos; s.r.put(o,b); s.pos+=len(b); return o
tw = FT(r)
B.patch_inplace(r)
print('inplace ok')
print('trainer', B.patch_trainer_names(r))
B.patch_ptr_text(r, tw); print('ptr_text ok')
print('plural', B.patch_item_plural(r))
print('easychat', B.patch_easychat(r, tw))
print('desc2', B.patch_desc2(r, tw))
print('move_desc2', B.patch_move_desc2(r, tw))
B.patch_money_box(r); print('money ok')
print('lv', B.patch_lv_literals(r, tw))
# battle first chars: simulate translation of 'Your' etc.
r.put(0x530488, enc('あなた') + b'\xff' * 2)
print('battle first', B.patch_battle_first_chars(r))
open(f'{JJP_SCR}/p104/t/parts.gba','wb').write(r.d)
