import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from common import *
src = open(f'{JJP_ROOT}/tools_ja/build.py', encoding='utf-8').read()
i = src.index('PTR_TEXT = [\n') + len('PTR_TEXT = [\n'); j = src.index('\n]\n', i) + 1
body = src[i:j]
OV = {0xCA09B4: 0x56E22C, 0xCB8CE0: 0x5B161C, 0x104F21C: 0xF78C80, 0xCA09E4: 0x56E25C, 0xCB8CEC: 0x5B1628, 0x104F20C: 0xF78D10,
      0x2719BC: 0x1FEDE0, 0x11A959C: 0xF993FC, 0xF85888: 0x964730}
out = []
for line in body.split('\n'):
    mm = re.match(r"^(\s*)\((0x[0-9A-F]+), ('.*?'), ('.*?')\),(.*)$", line)
    if not mm:
        out.append(line); continue
    ind, a, en, jp, rest = mm.groups(); a = int(a, 16); en_s = eval(en); jp_s = eval(jp)
    if a == 0x1ADDD0:
        continue    # 0x9C5297 の INPLACE へ
    if 0xB1FD5C <= a < 0xB1FD5C + 0x40 * 1000 and (a - 0xB1FD5C) % 0x40 == 0:
        new = 0x96F6C0 + (a - 0xB1FD5C)
    elif a in OV: new = OV[a]
    else: new = int(AM['map']['0x%X' % a]['new'], 16)
    v = struct.unpack_from('<I', NEW, new)[0] - 0x08000000
    e = NEW.find(b'\xff', v, v + 100)
    en_new = dec(NEW[v:e])
    assert en_new.lower() == en_s.lower(), (hex(a), en_s, en_new)
    out.append("%s(0x%X, %r, %r),%s" % (ind, new, en_new, jp_s, rest))
open(f'{JJP_SCR}/p104/ptr_new.txt', 'w').write('\n'.join(out))
print('\n'.join(out))
