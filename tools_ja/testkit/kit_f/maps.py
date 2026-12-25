# マップの頭・人・看板・マップのスクリプトを 出す（kit_e の 調べ）
#   python3 maps.py ROM 群 番号      … そのマップの イベントの 一覧
#   python3 maps.py ROM find 名前     … exp115 の map_groups.json で 名前から 群・番号
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct, json
d = open(sys.argv[1], 'rb').read()
R = 0x08000000
u32 = lambda o: struct.unpack_from('<I', d, o)[0]
u16 = lambda o: struct.unpack_from('<H', d, o)[0]
TABLE = 0x133CA28 if b'' else 0   # v1.0.4 の gMapGroups の 0 群目
J = json.load(open(f'{JJP_EXT}/exp115/data/maps/map_groups.json'))
FR = [g for g in J['group_order'] if g.endswith('_Frlg')]


def name(g, n):
    try: return J[FR[g]][n]
    except Exception: return '?'


def header(g, n, table=0x133CA1C):
    return u32(u32(table + 4 * g) - R + 4 * n) - R


def events(h):
    ev = u32(h + 4) - R
    no, nw, nc, nb = d[ev:ev + 4]
    lo, lw, lc, lb = [u32(ev + 4 + 4 * k) - R for k in range(4)]
    out = {'obj': [], 'warp': [], 'coord': [], 'bg': []}
    for k in range(no):
        o = lo + 24 * k
        out['obj'].append(dict(at=o, id=d[o], gfx=u16(o + 1), x=struct.unpack_from('<h', d, o + 4)[0],
                               y=struct.unpack_from('<h', d, o + 6)[0], script=u32(o + 16), flag=u16(o + 20), raw=d[o:o+24].hex()))
    for k in range(nw):
        o = lw + 8 * k
        out['warp'].append(dict(x=u16(o), y=u16(o + 2), wid=d[o + 5], map=d[o + 6], grp=d[o + 7]))
    for k in range(nc):
        o = lc + 16 * k
        out['coord'].append(dict(x=u16(o), y=u16(o + 2), var=u16(o + 6), val=u16(o + 8), script=u32(o + 12)))
    for k in range(nb):
        o = lb + 12 * k
        out['bg'].append(dict(x=u16(o), y=u16(o + 2), kind=d[o + 5], arg=u32(o + 8)))
    return ev, out


def mapscripts(h):
    p = u32(h + 8) - R
    out = []
    while d[p]:
        out.append((d[p], u32(p + 1)))
        p += 5
    return out


if __name__ == '__main__':
    if sys.argv[2] == 'find':
        for g, gn in enumerate(FR):
            for n, m in enumerate(J[gn]):
                if sys.argv[3].lower() in m.lower():
                    print(g, n, m)
        sys.exit()
    g, n = int(sys.argv[2]), int(sys.argv[3])
    h = header(g, n)
    print('%s  頭 %07X  レイアウト %08X  イベント %08X  スクリプト %08X' % (name(g, n), h, u32(h), u32(h + 4), u32(h + 8)))
    for t, p in mapscripts(h):
        print('  mapscript %d -> %08X' % (t, p))
    ev, e = events(h)
    print('  events at %07X' % ev)
    for k, v in e.items():
        for x in v:
            print('  ', k, {a: (hex(b) if isinstance(b, int) and b > 255 else b) for a, b in x.items()})
