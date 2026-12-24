from common import *
src = open('/home/claude/Journey-JP/tools_ja/build.py').read()
m = re.search(r'^PTR_TEXT = (\[.*?^\])', src, re.S|re.M)
PT = eval(m.group(1))
for slot, en, jp in PT:
    v = amap(slot); new = int(v['new'],16) if v and v.get('new') else None
    ov = struct.unpack_from('<I', OLD, slot)[0]-0x08000000
    os_ = s_at(OLD, ov)
    if new is None:
        print('%07X NONE %r' % (slot, en)); continue
    nv = struct.unpack_from('<I', NEW, new)[0]-0x08000000
    ns = s_at(NEW, nv) if 0<=nv<len(NEW) else None
    np_ = len(ptrs_to(NEW, nv)) if 0<=nv<len(NEW) else 0
    flag = 'OK' if ns == en else ('CI' if ns and ns.lower()==en.lower() else 'NG')
    print('%07X old->%07X %r | new %s ->%s %r nptr=%d conf=%s %s' % (slot, ov, os_, hex(new), hex(nv), ns, np_, v['conf'], flag))
