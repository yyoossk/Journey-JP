import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from cand import *
src = open(f'{JJP_ROOT}/tools_ja/build.py').read()
m = re.search(r'^INPLACE = (\[.*?^\])', src, re.S|re.M)
INPLACE = eval(m.group(1))
for off, en, jp, *room in INPLACE:
    if 0xC3833C <= off <= 0xC38A4C: continue
    v = amap(off); new = int(v['new'],16) if v and v.get('new') else None
    ff = OLD[off+len(enc(en))] == 0xff
    sc = best(off, en, ff)
    top = sc[0] if sc else None
    flag = '' if top and top[1] == new and (len(sc)==1 or sc[1][0] < top[0]) else '  <<<<'
    print('%07X am=%s best=%s %s %r%s' % (off, hex(new) if new else None, [(s, hex(c)) for s, c in sc[:3]], len(sc), en[:25], flag))
