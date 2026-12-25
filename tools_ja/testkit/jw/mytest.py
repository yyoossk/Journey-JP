import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os, zlib
sys.path.insert(0, f'{JJP_ROOT}/tools_ja')
os.chdir(f'{JJP_ROOT}')
import build
from charmap import enc
r = build.Rom(open(build.SRC, 'rb').read())
assert zlib.crc32(r.d) == build.SRC_CRC
build.free_trainer_slide_table(r)
try:
    build.patch_japanese_font(r)
except SystemExit as e:
    print('font not ported, minimal hook:', e)
    r.hook(0x27448C, bytes.fromhex('f0b5de4657464e46'), '''
        push {r4, r5, r6, r7, lr}
        mov lr, r11
        mov r7, r10
        mov r6, r9
        movs r2, #0x23
        ldrb r1, [r0, r2]
        movs r2, #0x20
        orrs r1, r2
        ldr r3, [r0]
        ldrb r3, [r3]
        cmp r3, #0xF0
        beq 1f
        cmp r3, #0xA1
        blo 2f
        cmp r3, #0xAA
        bls 1f
        cmp r3, #0xBA
        blo 2f
        cmp r3, #0xEE
        bhi 2f
1:
        bics r1, r2
2:
        movs r2, #0x23
        strb r1, [r0, r2]
        ldr r3, =RET
        bx r3
        .ltorg
    ''')
class TW:
    def __init__(s, r, a, b): s.r, s.pos, s.end = r, a, b
    def alloc(s, b):
        b = b + b'\xff'; o = s.pos; s.r.put(o, b); s.pos += len(b); return o
tw = TW(r, build.DATA_BASE, build.DATA_END)
if 'names' in sys.argv:
    try:
        print('trainer names', build.patch_trainer_names(r))
    except BaseException as e:
        print('trainer names failed', repr(e)[:300])
A = build.alloc_raw
import type_icons, dex_tabs, dex_gfx, battle_fixes, dex_fixes, dexnav_fixes
print('type_icons', type_icons.patch(r, enc, A, tw))
print('dex_tabs', dex_tabs.patch(r, enc, A, tw))
print('dex_gfx bg', dex_gfx.patch_bg(r, enc, A, tw))
print('dex_gfx search', dex_gfx.patch_search(r, enc, A, tw))
print('dex_gfx', dex_gfx.patch(r, enc, A, tw))
print('battle_fixes', battle_fixes.patch(r, enc, A, tw))
print('dex_fixes', dex_fixes.patch(r, enc, A, tw))
print('dexnav_fixes', dexnav_fixes.patch(r, enc, A, tw))
print('code %X data %X' % (r.code, tw.pos))
open(f'{JJP_SCR}/jw/t/my_jp.gba', 'wb').write(r.d)
