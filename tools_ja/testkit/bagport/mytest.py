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
build.free_trainer_slide_table(r)
if os.environ.get('FONT'):
    build.patch_japanese_font(r)
class TW:
    def __init__(self, r, b, e):
        self.r, self.pos, self.end = r, b, e
    def alloc(self, b):
        b = b + b'\xff'
        o = self.pos
        self.r.put(o, b)
        self.pos += len(b)
        return o
tw = TW(r, build.DATA_BASE, build.DATA_END) if os.environ.get('FASTTW') else build.TextWriter(r, build.DATA_BASE, build.DATA_END)
alloc_raw = build.alloc_raw
import more_gfx, bag_gfx, misc_fixes, final_fixes, bag_info_fixes, ptr_audit_fix
print('more_gfx', more_gfx.patch(r, enc, alloc_raw, tw))
print('bag_gfx', bag_gfx.patch(r, enc, alloc_raw, tw))
print('misc_fixes', misc_fixes.patch(r, enc, alloc_raw, tw))
print('final_fixes', final_fixes.patch(r, enc, alloc_raw, tw))
print('bag_info_fixes', bag_info_fixes.patch(r, enc, alloc_raw, tw))
print('ptr_audit_fix', ptr_audit_fix.patch(r, enc, alloc_raw, tw))
print('code %X data %X' % (r.code, tw.pos))
if len(sys.argv) > 1:
    open(sys.argv[1], 'wb').write(r.d)
