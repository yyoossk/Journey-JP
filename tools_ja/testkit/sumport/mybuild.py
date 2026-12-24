"""自分のモジュールだけを v1.0.4 に当てたテスト用 ROM（/tmp/sumport/my_jp.gba）を作る"""
import sys, os, zlib, struct
sys.path.insert(0, '/home/claude/Journey-JP/tools_ja')
os.chdir('/home/claude/Journey-JP')
import build
from charmap import enc
r = build.Rom(open(build.SRC, 'rb').read())
assert zlib.crc32(r.d) == build.SRC_CRC
build.free_trainer_slide_table(r)
build.patch_japanese_font(r)


class TW:
    def __init__(s, r):
        s.r = r; s.pos = build.DATA_BASE; s.end = build.DATA_END; s.starts = []

    def alloc(s, b):
        b = b + b'\xff'
        o = s.pos; s.r.put(o, b); s.pos += len(b); return o


tw = TW(r)
A = build.alloc_raw
# 文の書きかえで あいた所のかわり：英語の長い文を 1 つ FF にする（summary_labels の飛び先用）
t = 0x45D7E6
e = r.d.find(b'\xff', t)
r.d[t:e + 1] = b'\xff' * (e + 1 - t)
import naming_labels, naming_kb, party_ability_gfx, summary_labels, summary_fixes, form_fixes, summary_fixes2, summary_fixes3
naming_labels.patch(r)
naming_kb.patch(r, lambda b: tw.alloc(b[:-1]) if b.endswith(b'\xff') else A(tw, b))
if 'type_icons' in sys.argv:
    import type_icons
    print('type_icons', type_icons.patch(r, enc, A, tw))
print('party_ability_gfx', party_ability_gfx.patch(r, enc, A, tw))
print('summary_labels', summary_labels.patch(r, tw, enc, A))
print('summary_fixes', summary_fixes.patch(r, enc, A, tw))
print('form_fixes', form_fixes.patch(r, enc, A, tw))
print('summary_fixes2', summary_fixes2.patch(r, enc, A, tw))
print('summary_fixes3', summary_fixes3.patch(r, enc, A, tw))
print('code %X data %X' % (r.code, tw.pos))
open('/tmp/sumport/my_jp.gba', 'wb').write(r.d)
