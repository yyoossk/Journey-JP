# マスタートレーナー（#49）の データを 作る → tools_ja/kit_f_master.json
#   python3 -I gen_master.py FRLG+のソース(/tmp/kitf/frlgplus) [Journey v1.0.4 の ROM]
# もと：FRLG+（Deokishisu/FRLG-Plus）の src/data/master_trainers.h・master_trainer_parties.h・data/maps/*/map.json
#       （キット tools/gen_master.py と 同じ 読み方。名前の 日本語も キットの NAMES）
# Journey の マップは FRLG から かわっているので、おく 場所は Journey v1.0.4 の マップで たしかめ、
# かべ・人・看板・ワープの 上なら いちばん 近い あいた ところへ ずらす（ずらした 数は 出す）。
import sys, os, re, json, glob, struct, collections
F = sys.argv[1].rstrip('/') + '/'
ROM = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/Journey-JP/roms/journey_v104.gba'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit_f_master.json')
EXP = '/home/claude/exp117/include/constants/'
d = open(ROM, 'rb').read()
u16 = lambda o: struct.unpack_from('<H', d, o)[0]
u32 = lambda o: struct.unpack_from('<I', d, o)[0]

NAMES = dict(BULBASAUR='レナ', IVYSAUR='カトリーナ', VENUSAUR='サリー', CHARMANDER='ティム', CHARMELEON='クリス', CHARIZARD='エドモンド',
    SQUIRTLE='スージー', WARTORTLE='プリタ', BLASTOISE='テッサ', CATERPIE='ジェイク', METAPOD='ブライソン', BUTTERFREE='ボビー',
    WEEDLE='スコット', KAKUNA='ケニー', BEEDRILL='テリー', PIDGEY='ルーイ', PIDGEOTTO='ハウイー', PIDGEOT='ワイアット',
    RATTATA='ブレット', RATICATE='デニス', SPEAROW='ラルフ', FEAROW='セオ', EKANS='ハーバート', ARBOK='アダム', PIKACHU='イクエ',
    RAICHU='ロッテ', SANDSHREW='ポール', SANDSLASH='ベン', NIDORAN_F='ロニー', NIDORINA='フレッド', NIDOQUEEN='パーシー',
    NIDORAN_M='アルビン', NIDORINO='デイブ', NIDOKING='カールトン', CLEFAIRY='チェル', CLEFABLE='サンドラ', VULPIX='フィン',
    NINETALES='アーノルド', JIGGLYPUFF='マージ', WIGGLYTUFF='ユミ', ZUBAT='ウエスト', GOLBAT='キートン', ODDISH='エイミー',
    GLOOM='エマ', VILEPLUME='サトコ', PARAS='エバン', PARASECT='ハンス', VENONAT='オリー', VENOMOTH='ラヨシュ', DIGLETT='コリン',
    DUGTRIO='デクスター', MEOWTH='ケン', PERSIAN='ショーン', PSYDUCK='ニコル', GOLDUCK='カミーユ', MANKEY='タダシ', PRIMEAPE='カノウ',
    GROWLITHE='オースチン', ARCANINE='サッチ', POLIWAG='ビッキー', POLIWHIRL='キンバリー', POLIWRATH='ユエン', ABRA='アンジェロ',
    KADABRA='ハイメ', ALAKAZAM='フレイザー', MACHOP='マサヒロ', MACHOKE='リュウジ', MACHAMP='ランディ', BELLSPROUT='ハナ',
    WEEPINBELL='エミリー', VICTREEBEL='ダイアン', TENTACOOL='フランシス', TENTACRUEL='メルビン', GEODUDE='アーウィン',
    GRAVELER='ディラン', GOLEM='バレンチノ', PONYTA='ギャレット', RAPIDASH='レイモンド', SLOWPOKE='ジル', SLOWBRO='ハルカ',
    MAGNEMITE='マレー', MAGNETON='ジュリアン', FARFETCHD='モー', DODUO='バーニー', DODRIO='シーモア', SEEL='アイナ', DEWGONG='ロイス',
    GRIMER='コリー', MUK='ゴードン', SHELLDER='シェリー', CLOYSTER='ローズ', GASTLY='アリン', HAUNTER='ダニー', GENGAR='ロス',
    ONIX='ジム', DROWZEE='アントン', HYPNO='ブラド', KRABBY='カール', KINGLER='レオポルド', VOLTORB='ハンフリー', ELECTRODE='エルトン',
    EXEGGCUTE='サマー', EXEGGUTOR='シンディ', CUBONE='リヒター', MAROWAK='ジュリアス', HITMONLEE='チェン', HITMONCHAN='ウォン',
    LICKITUNG='シド', KOFFING='アルバート', WEEZING='ドニー', RHYHORN='ファルカス', RHYDON='ユージン', CHANSEY='ミズキ',
    TANGELA='ハーリーン', KANGASKHAN='マック', HORSEA='ビバリー', SEADRA='ルーシー', GOLDEEN='エベット', SEAKING='アリアナ',
    STARYU='ジョー', STARMIE='ハリソン', MR_MIME='ルイ', SCYTHER='ルーイー', JYNX='エイブリー', ELECTABUZZ='リーバイ', MAGMAR='ジェイス',
    PINSIR='リョウタ', TAUROS='ジャクソン', MAGIKARP='イーストン', GYARADOS='ドミニク', LAPRAS='ヘイゼル', EEVEE='アオイ',
    VAPOREON='ユエ', JOLTEON='アルフォン', FLAREON='ダックス', PORYGON='ジョーダン', OMANYTE='コルソン', OMASTAR='ライオネル',
    KABUTO='バーナビー', KABUTOPS='ケンジ', AERODACTYL='ヒサト', SNORLAX='ジェイ', DRATINI='ジラード', DRAGONAIR='アルジュン',
    DRAGONITE='グレイソン')
NATURES = ['HARDY', 'LONELY', 'BRAVE', 'ADAMANT', 'NAUGHTY', 'BOLD', 'DOCILE', 'RELAXED', 'IMPISH', 'LAX', 'TIMID', 'HASTY', 'SERIOUS',
           'JOLLY', 'NAIVE', 'MODEST', 'MILD', 'QUIET', 'BASHFUL', 'RASH', 'CALM', 'GENTLE', 'SASSY', 'CAREFUL', 'QUIRKY']
NOBATTLE = [132, 144, 145, 146, 150, 151]
# キットの 文の しゅるい（0 lass/beauty/swimmer, 1 bird keeper/cooltrainer, 2 black belt/hiker, 3 bug catcher/youngster, 4 psychic/scientist）
SCRIPT_CLASS = {'LASS': 0, 'BEAUTY': 0, 'SWIMMER_F': 0, 'BIRD_KEEPER': 1, 'COOLTRAINER': 1, 'BLACK_BELT': 2, 'HIKER': 2,
                'BUG_CATCHER': 3, 'YOUNGSTER': 3, 'PSYCHIC': 4, 'SCIENTIST': 4}
# Journey（expansion の FRLG）の トレーナーの しゅるい（gTrainers で しらべた）
JCLASS = {'YOUNGSTER': 0x42, 'BUG_CATCHER': 0x43, 'LASS': 0x44, 'HIKER': 0x4A, 'BEAUTY': 0x52, 'SWIMMER_F': 0x53, 'PSYCHIC': 0x54,
          'BIRD_KEEPER': 0x58, 'BLACK_BELT': 0x59, 'SCIENTIST': 0x5B, 'COOLTRAINER': 0x5F}


def cdefs(path, pat=r'#define (\w+)\s+(\d+)'):
    return {k: int(v) for k, v in re.findall(pat, open(path).read())}


SPEC = cdefs(F + 'include/constants/species.h')
MOVE = cdefs(F + 'include/constants/moves.h')
EITEM = {k: int(v) for k, v in re.findall(r'\b(ITEM_\w+) = (\d+)', open(EXP + 'items.h').read())}
EITEM['ITEM_CHERI_BERRY'] = 514
ALIAS = {'ITEM_BRIGHTPOWDER': 'ITEM_BRIGHT_POWDER', 'ITEM_TWISTEDSPOON': 'ITEM_TWISTED_SPOON', 'ITEM_BLACKGLASSES': 'ITEM_BLACK_GLASSES',
         'ITEM_SILVERPOWDER': 'ITEM_SILVER_POWDER', 'ITEM_NEVERMELTICE': 'ITEM_NEVER_MELT_ICE', 'ITEM_DEEPSEATOOTH': 'ITEM_DEEP_SEA_TOOTH',
         'ITEM_DEEPSEASCALE': 'ITEM_DEEP_SEA_SCALE', 'ITEM_THICKCLUB': 'ITEM_THICK_CLUB', 'ITEM_LIGHTBALL': 'ITEM_LIGHT_BALL', 'ITEM_STICK': 'ITEM_LEEK', 'ITEM_CHERI_BERRY': 'ITEM_CHERI_BERRY'}


def item(n):
    if n == 'ITEM_NONE': return 0
    n = ALIAS.get(n, n)
    assert n in EITEM, n
    return EITEM[n]


h = open(F + 'src/data/master_trainers.h').read()
ents = re.findall(r'\[(MASTER_\w+)\] = \{(.*?)\n    \},', h, re.S)
mid = cdefs(F + 'include/constants/master_opponents.h', r'#define (MASTER_\w+) (\d+)')
pblocks = dict(re.findall(r'sParty_(Master\w+)\[\] = \{(.*?)\n\};', open(F + 'src/data/master_trainer_parties.h').read(), re.S))


def parse_mons(block):
    out = []
    for m in re.findall(r'\{(.*?)\n    \}', block, re.S):
        g = lambda k: re.search(r'\.%s = ([^,\n]+)' % k, m).group(1).strip()
        evs = [int(x) for x in re.search(r'\.evs = \{([^}]*)\}', m).group(1).split(',')]
        mv = [x.strip() for x in re.search(r'\.moves = \{([^}]*)\}', m).group(1).split(',')]
        out.append(dict(iv=int(g('iv')), lvl=int(g('lvl')), evs=evs, nature=NATURES.index(g('nature').replace('NATURE_', '')),
                        species=SPEC[g('species')], item=item(g('heldItem')), ability=int(g('abilityNum')),
                        moves=[MOVE[x] for x in mv]))
    return out


trainers = {}
for k, b in ents:
    if k == 'MASTER_NONE': continue
    cl = re.search(r'trainerClass = TRAINER_CLASS_(\w+)', b).group(1)
    if cl == 'PKMN_TRAINER': continue
    sp = mid[k]
    pn = re.search(r'party = CUSTOM_MOVES_EVS\(sParty_(\w+)\)', b).group(1)
    mon = parse_mons(pblocks[pn])[0]
    assert mon['species'] == sp
    female = 'FEMALE' in re.search(r'encounterMusic_gender = ([^,]+),', b).group(1)
    trainers[sp] = dict(key=k[7:], cls=cl, jcls=JCLASS[cl], scls=SCRIPT_CLASS[cl], name=NAMES[k[7:]], female=female, mon=mon)
assert len(trainers) == 145
oak = parse_mons(re.search(r'sParty_MasterOak\[\] = \{(.*?)\n\};', open(F + 'src/data/trainer_parties.h').read(), re.S).group(1))

# ---- Journey の マップ（FRLG の 名前 → 群・番号。群は gMapGroups の 34 から）
J = json.load(open('/home/claude/exp115/data/maps/map_groups.json'))
FR = [g for g in J['group_order'] if g.endswith('_Frlg')]
idx = {}
for gi, gn in enumerate(FR):
    for ni, m in enumerate(J[gn]):
        idx[m[:-5] if m.endswith('_Frlg') else m] = (gi + 34, ni)
MAPGROUPS = 0x133C994


def header(g, n):
    return u32(u32(MAPGROUPS + 4 * g) - 0x08000000 + 4 * n) - 0x08000000


def mapinfo(g, n):
    hd = header(g, n)
    lay = u32(hd) - 0x08000000
    w, hh = struct.unpack_from('<ii', d, lay)
    mp = u32(lay + 12) - 0x08000000
    prim, sec = u32(lay + 16) - 0x08000000, u32(lay + 20) - 0x08000000
    frlg = d[lay + 24]
    ev = u32(hd + 4) - 0x08000000
    no, nw, nc, nb = d[ev:ev + 4]
    occ = set()
    op = u32(ev + 4) - 0x08000000
    for k in range(no):
        occ.add(struct.unpack_from('<hh', d, op + 24 * k + 4))
    wp = u32(ev + 8) - 0x08000000
    for k in range(nw):
        occ.add(struct.unpack_from('<hh', d, wp + 8 * k))
    cp = u32(ev + 12) - 0x08000000
    for k in range(nc):
        occ.add(struct.unpack_from('<hh', d, cp + 16 * k))
    bp = u32(ev + 16) - 0x08000000
    for k in range(nb):
        occ.add(struct.unpack_from('<hh', d, bp + 12 * k))
    npri = 640 if frlg else 512

    def tile(x, y):
        if not (0 <= x < w and 0 <= y < hh): return None
        v = u16(mp + 2 * (y * w + x))
        mt, col, el = v & 0x3FF, (v >> 10) & 3, v >> 12
        ts, i = (prim, mt) if mt < npri else (sec, mt - npri)
        attrs = u32(ts + 16) - 0x08000000
        a = u32(attrs + 4 * i) if frlg else u16(attrs + 2 * i)
        beh = a & 0x1FF if frlg else a & 0xFF
        return col, el, beh
    return dict(w=w, h=hh, occ=occ, tile=tile, no=no, hdr=hd)


WATER = {0x10, 0x11, 0x12, 0x13, 0x15, 0x1B}  # FRLG の 番号（metatile_behaviors_frlg.h）の みず
GRASS = {0x02, 0x03}

place = []
moved = []
MT = {'MOVEMENT_TYPE_NONE': 8, 'MOVEMENT_TYPE_FACE_UP': 7, 'MOVEMENT_TYPE_FACE_DOWN': 8, 'MOVEMENT_TYPE_FACE_LEFT': 9, 'MOVEMENT_TYPE_FACE_RIGHT': 10}
cache = {}
taken = collections.defaultdict(set)
for fn in sorted(glob.glob(F + 'data/maps/*/map.json')):
    m = json.load(open(fn))
    for o in m.get('object_events', []):
        s = o.get('script', '')
        if not s.startswith('MasterTrainer_EventScript_'): continue
        key = s[len('MasterTrainer_EventScript_'):].upper().replace('NIDORANF', 'NIDORAN_F').replace('NIDORANM', 'NIDORAN_M').replace('MRMIME', 'MR_MIME')
        sp = mid['MASTER_' + key]
        g, n = idx[m['name']]
        if (g, n) not in cache: cache[(g, n)] = mapinfo(g, n)
        mi = cache[(g, n)]
        swim = o['graphics_id'] == 'OBJ_EVENT_GFX_SWIMMER_F_WATER'
        x0, y0 = o['x'], o['y'] + (1 if m['name'] == 'Route12' else 0)

        def ok(x, y):
            t = mi['tile'](x, y)
            if t is None or (x, y) in mi['occ'] or (x, y) in taken[(g, n)]: return False
            col, el, beh = t
            if swim:
                return beh in WATER
            return col == 0 and beh not in WATER and el in (0, 3, 4)
        x0 = min(max(x0, 0), mi['w'] - 1); y0 = min(max(y0, 0), mi['h'] - 1)
        best = None
        for tries in range(2):
            for r_ in range(0, 40):
                for dy in range(-r_, r_ + 1):
                    for dx in range(-r_, r_ + 1):
                        if max(abs(dx), abs(dy)) != r_: continue
                        if ok(x0 + dx, y0 + dy):
                            best = (x0 + dx, y0 + dy); break
                    if best: break
                if best: break
            if best or not swim: break
            swim = False                      # みずが ない ときは りくの すがた
        assert best, (m['name'], key, x0, y0)
        if best != (x0, y0): moved.append((m['name'], key, (x0, y0), best))
        taken[(g, n)].add(best)
        el = mi['tile'](*best)[1]
        place.append(dict(map=m['name'], g=g, n=n, sp=sp, swim=swim, water=(o['graphics_id'] == 'OBJ_EVENT_GFX_SWIMMER_F_WATER'), x=best[0], y=best[1], elev=(el if el else 3), mt=MT.get(o['movement_type'], 8)))
assert len(place) == 151 and len({p['sp'] for p in place}) == 151, len(place)

# 案内の 子（マサラ）と しょうごうの 人（タマムシマンション 3F）
extra = {}
for nm, scr in [('PalletTown', 'PalletTown_EventScript_MasterYoungster'), ('CeladonCity_Condominiums_3F', 'CeladonCity_Condominiums_3F_EventScript_TitleGiver')]:
    m = json.load(open(F + 'data/maps/%s/map.json' % nm))
    o = [o for o in m['object_events'] if o.get('script') == scr][0]
    g, n = idx[nm]
    mi = mapinfo(g, n)
    x0, y0 = o['x'], o['y']
    best = None
    for r_ in range(0, 6):
        for dy in range(-r_, r_ + 1):
            for dx in range(-r_, r_ + 1):
                if max(abs(dx), abs(dy)) != r_: continue
                t = mi['tile'](x0 + dx, y0 + dy)
                if t and t[0] == 0 and (x0 + dx, y0 + dy) not in mi['occ'] and t[2] not in WATER:
                    best = (x0 + dx, y0 + dy); break
            if best: break
        if best: break
    if best != (x0, y0): moved.append((nm, scr, (x0, y0), best))
    extra[nm] = dict(g=g, n=n, x=best[0], y=best[1], mt=MT.get(o['movement_type'], 8))

# キットの 日本語の 文（port-overlay/data/hooks/master_trainers.s の JpMaster_Text_*）
KIT_S = '/home/claude/gunk_kit/source/port-overlay/data/hooks/master_trainers.s'
texts = {}
cur = None
for line in open(KIT_S, encoding='utf-8'):
    m = re.match(r'^(JpMaster_Text_\w+):', line)
    if m:
        cur = m.group(1)[len('JpMaster_Text_'):]; texts[cur] = ''; continue
    m = re.match(r'^\s*\.string "(.*)"', line)
    if m and cur:
        texts[cur] += m.group(1)
        if texts[cur].endswith('$'):
            texts[cur] = texts[cur][:-1]; cur = None
json.dump(dict(texts=texts, trainers={str(k): v for k, v in trainers.items()}, place=place, oak=oak, extra=extra, nobattle=NOBATTLE),
          open(OUT, 'w'), ensure_ascii=False, indent=0)
print('trainers', len(trainers), 'placements', len(place), 'maps', len({(p['g'], p['n']) for p in place}), 'moved', len(moved))
for x in moved: print('  ずらした', x)
