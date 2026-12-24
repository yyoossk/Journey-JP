import sys, os, struct
sys.path.insert(0, '/home/claude/Journey-JP/tools_ja')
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
open('/tmp/p104/t/parts.gba','wb').write(r.d)
