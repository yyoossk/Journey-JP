# マスタートレーナー（#49）の データを 作る → tools_ja/kit_f_master.json
#   python3 -I gen_master.py [FRLG+のソース（初期値 ext/FRLG-Plus。setup.sh --all で 取ってくる。コミットは tools_ja/third_party.txt）] [Journey v1.0.4 の ROM]
# もと：FRLG+（Deokishisu/FRLG-Plus）の src/data/master_trainers.h・master_trainer_parties.h・data/maps/*/map.json
#       （キット tools/gen_master.py と 同じ 読み方。名前の 日本語も キットの NAMES）
# Journey の マップは FRLG から かわっているので、おく 場所は Journey v1.0.4 の マップで たしかめ、
# かべ・人・看板・ワープの 上なら いちばん 近い あいた ところへ ずらす（ずらした 数は 出す）。
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os, re, json, glob, struct, collections
F = (sys.argv[1] if len(sys.argv) > 1 else JJP_EXT + '/FRLG-Plus').rstrip('/') + '/'
ROM = sys.argv[2] if len(sys.argv) > 2 else f'{JJP_ROOT}/roms/journey_v104.gba'
OUT = os.environ.get('MASTER_OUT') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit_f_master.json')
EXP = f'{JJP_EXT}/exp117/include/constants/'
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
J = json.load(open(f'{JJP_EXT}/exp115/data/maps/map_groups.json'))
FR = [g for g in J['group_order'] if g.endswith('_Frlg')]
idx = {}
for gi, gn in enumerate(FR):
    for ni, m in enumerate(J[gn]):
        idx[m[:-5] if m.endswith('_Frlg') else m] = (gi + 34, ni)
# Journey の マップは FRLG から かわっている（町・道路は Journey の メタタイル（isFrlg 2 ＝ u16 の 属性）、
# 人・木・柵が ふえた ところ、行けなく なった マップ（ロケット団の アジト・12ばんどうろの 北の ゲート）も ある）。
# reach_ms.py で マサラから 歩き・なみのりで たどれる マスを もとめ、つぎの ときだけ おく：
#   りく：あたり なし・水で ない・だんさで ない・高さ 0/3/4、みず（FRLG+ の およぐ 人）：あたり なし・なみのりの 水・高さ 1
#   ・その マスに 立てる（たどれる）・となりの たどれる マスから 話せる（高さが あう）・ワープの となりで ない
#   ・おいても まわりの マスが つながった まま（通り道・行きどまりを ふさがない）・まわり（±9・±8）の 人が 11 人 まで
# だめなら いちばん 近い ところへ ずらす（ずらした 数は 出す）。行けない マップの 人は MAP_MOVE の マップへ。
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reach_ms as RM
W = RM.World(d)
SEEN = W.from_pallet()
BY = RM.index(SEEN)
POS2 = {}
for s_ in SEEN: POS2.setdefault(s_[:2], set()).add(s_[2:4])
# アジトの 4 人は タマムシシティの ゲームコーナーの まえ（ゲームコーナーの 中は 人が 多く、16 人の わくを こえて 出てこない）
MAP_MOVE = {'RocketHideout_B1F': ('CeladonCity', 38, 23), 'RocketHideout_B2F': ('CeladonCity', 32, 24),
            'RocketHideout_B3F': ('CeladonCity', 41, 21), 'RocketHideout_B4F': ('CeladonCity', 44, 23),
            'Route12_NorthEntrance_2F': ('Route12', 14, 11)}


def mapinfo(g, n):
    m = W.map(g, n)
    occ = {(o['x'], o['y']) for o in m['objs']} | {(w['x'], w['y']) for w in m['warps']} | m['coords'] | m['bgs']
    return dict(w=m['w'], h=m['h'], occ=occ, tile=m['tile'], warps={(w['x'], w['y']) for w in m['warps']}, m=m)


# おして うごく・すべる・よこの かいだん（Journey の 町は エメラルドの 番号 0x49〜0x4F）・ながれ・まわる・こおり・スイッチ
NOSTAND = set(range(0x40, 0x59)) | {0x20, 0x23, 0x26, 0x27}
SURFOK = RM.SURF - {0x13, 0x50, 0x51, 0x52, 0x53}     # たきのぼり・ながれの 水には おかない


def connected_without(g, n, x, y, taken_):
    """(x, y) を ふさいでも となりの たどれる マスが つながった まま か（その マップの たどれる マスの 中で）"""
    pos = POS2.get((g, n), set())
    nb = [(x + dx, y + dy) for dx, dy, _ in RM.DIRS if (x + dx, y + dy) in pos and (x + dx, y + dy) not in taken_]
    if len(nb) <= 1:
        return len(nb) == 1             # 行きどまりの おく（となりが 1 マス）は ふさいでも ほかに 行けなく ならない
    seen_, q = {nb[0]}, [nb[0]]
    want = set(nb[1:])
    while q and want and len(seen_) < 6000:
        cx, cy = q.pop()
        for dx, dy, _ in RM.DIRS:
            t_ = (cx + dx, cy + dy)
            if t_ in pos and t_ not in seen_ and t_ != (x, y) and t_ not in taken_:
                seen_.add(t_); q.append(t_); want.discard(t_)
    return not want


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
        mname = m['name']
        x0, y0 = o['x'], o['y'] + (1 if mname == 'Route12' else 0)
        if mname in MAP_MOVE:
            moved.append((mname, key, (x0, y0), MAP_MOVE[mname]))
            mname, x0, y0 = MAP_MOVE[mname]
        g, n = idx[mname]
        if (g, n) not in cache: cache[(g, n)] = mapinfo(g, n)
        mi = cache[(g, n)]
        assert (g, n) in POS2, ('マップに 行けない', mname)
        swim = o['graphics_id'] == 'OBJ_EVENT_GFX_SWIMMER_F_WATER'

        def ok(x, y):
            t = mi['tile'](x, y)
            if t is None or (x, y) in mi['occ'] or (x, y) in taken[(g, n)]: return False
            col, el, beh = t
            if col or (x, y) not in POS2[(g, n)]: return False
            if swim:
                if beh not in SURFOK or el != 1: return False
            elif beh in RM.SURF or beh in RM.JUMP or beh in NOSTAND or el not in (0, 3, 4):
                return False
            if any((x + dx, y + dy) in mi['warps'] for dx, dy, _ in RM.DIRS): return False
            near = sum(1 for o in mi['m']['objs'] if abs(o['x'] - x) <= 9 and abs(o['y'] - y) <= 8)
            near += sum(1 for tx, ty in taken[(g, n)] if abs(tx - x) <= 9 and abs(ty - y) <= 8)
            if near > 11: return False                    # 画面の まわりの 人が 多いと 出てこない（つれあるきと 主人公で 16）
            e = el if el else 3
            if not [1 for tx, ty, _ in RM.talk_from(BY, g, n, x, y, e) if (tx, ty) not in taken[(g, n)]]: return False
            return connected_without(g, n, x, y, taken[(g, n)])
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
        assert best, (mname, key, x0, y0)
        if best != (x0, y0): moved.append((mname, key, (x0, y0), best))
        taken[(g, n)].add(best)
        el = mi['tile'](*best)[1]
        place.append(dict(map=mname, g=g, n=n, sp=sp, swim=swim, water=(o['graphics_id'] == 'OBJ_EVENT_GFX_SWIMMER_F_WATER'), x=best[0], y=best[1], elev=(el if el else 3), mt=MT.get(o['movement_type'], 8)))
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
                x, y = x0 + dx, y0 + dy
                t = mi['tile'](x, y)
                if (t and t[0] == 0 and (x, y) not in mi['occ'] and t[2] not in RM.SURF and (x, y) in POS2[(g, n)]
                        and RM.talk_from(BY, g, n, x, y, 3) and connected_without(g, n, x, y, taken[(g, n)])):
                    best = (x, y); break
            if best: break
        if best: break
    if best != (x0, y0): moved.append((nm, scr, (x0, y0), best))
    taken[(g, n)].add(best)
    extra[nm] = dict(g=g, n=n, x=best[0], y=best[1], mt=MT.get(o['movement_type'], 8))

# キットの 日本語の 文（port-overlay/data/hooks/master_trainers.s の JpMaster_Text_*）
KIT_S = f'{JJP_EXT}/FireRed-Gunk-JP/port-overlay/data/hooks/master_trainers.s'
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
