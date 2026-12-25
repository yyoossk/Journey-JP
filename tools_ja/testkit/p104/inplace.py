import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from common import *
import importlib.util, ast
src = open(f'{JJP_ROOT}/tools_ja/build.py').read()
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
