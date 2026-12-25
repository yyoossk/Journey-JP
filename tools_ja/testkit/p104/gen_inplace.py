import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from common import *
src = open(f'{JJP_ROOT}/tools_ja/build.py').read()
m = re.search(r'^INPLACE = \[\n(.*?)^\]', src, re.S|re.M)
body = m.group(1)
OV = {0x11392D8: 0xFA4A20, 0xEF0354: 0xFA56D4, 0xEF0F58: 0x6FF6E8, 0xBE18AE: 0x527B3C,
      0xF5A46F: 0x8BF5CC, 0xF5A48A: 0x8BF5E8, 0xC2C65B: 0x531003, 0x10819B0: 0xFAFF78,
      0xFE924C: 0x9BC858, 0xFED4DC: 0xFA7948, 0xF82148: 0x94718C, 0xF82158: 0x94719C, 0xF82168: 0x9471AC,
      0xC48688: 0xFA3038, 0xC4868C: 0xFA3034, 0xC486A8: 0xFA2FA8, 0xC486B0: 0xFA2FA4, 0xF8567C: 0xFA35A0,
      0xCB1B9E: 0x577788, 0xFED524: 0x9BE988}
JPOV = {0xF5A46F: ' ようこそ でんどういりへ！', 0xF5A48A: ' ポケモン ジャーニー v1.0.4', 0xCB1B9E: 'バッグが いっぱいなので\\nざいりょうは そのまま のこした'}
out = []
for line in body.split('\n'):
    mm = re.match(r"^(\s*)\((0x[0-9A-F]+), ('.*?'), ('.*?')(, \d+)?\),(.*)$", line)
    if not mm:
        out.append(line); continue
    ind, a, en, jp, room, rest = mm.groups()
    a = int(a, 16); en_s = eval(en); jp_s = eval(jp)
    if 0xC3833C <= a <= 0xC38A4C:
        new = 0x52F0B8 + (a - 0xC3833C)
    elif a in OV:
        new = OV[a]
    else:
        new = int(AM['map']['0x%X' % a]['new'], 16)
    L = len(enc(en_s))
    # new english = NEW string bytes of same length region up to FF (for strings not ending at FF in OLD keep length)
    if OLD[a + L] == 0xFF or a in OV:
        e = NEW.find(b'\xff', new, new + 300)
        en_new = dec(NEW[new:e])
    else:
        en_new = dec(NEW[new:new + L])
    if a in JPOV: jp_s = JPOV[a]
    assert en_new.lower().strip() == en_s.lower().strip() or a in (0xF5A48A, 0xBE18AE), (hex(a), en_s, en_new)
    # room: for strings where old room == len(en)+1 etc keep
    r_ = room or ''
    out.append("%s(0x%X, %r, %r%s),%s" % (ind, new, en_new, jp_s, r_, rest))
    if en_new != en_s or new != a and False: pass
open(f'{JJP_SCR}/p104/inplace_new.txt', 'w').write('\n'.join(out))
