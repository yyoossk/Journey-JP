import sys, os, zlib
sys.path.insert(0, '/home/claude/Journey-JP/tools_ja')
os.chdir('/home/claude/Journey-JP')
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
