from common import *
import importlib.util, ast
src = open('/home/claude/Journey-JP/tools_ja/build.py').read()
m = re.search(r'^INPLACE = (\[.*?^\])', src, re.S|re.M)
INPLACE = eval(m.group(1))
for off, en, jp, *room in INPLACE:
    e = enc(en)
    v = amap(off); new = int(v['new'],16) if v and v.get('new') else None
    ok = new is not None and NEW[new:new+len(e)] == e
    okci = new is not None and NEW[new:new+len(e)].lower() == e.lower()
    hits = findall(NEW, e + (b'' if en.endswith(' ') else b''))
    pre = NEW[new-1] if new else None
    pt = ptrs_to(NEW, new) if new else []
    print('%07X -> %s %s %s pre=%s ptrs=%s hits=%d %r' % (off, hex(new) if new else None, 'OK' if ok else ('CI' if okci else 'NG'), v['conf'] if v else '', '%02X'%pre if pre is not None else '-', [hex(x) for x in pt][:4], len(hits), en[:30]))
