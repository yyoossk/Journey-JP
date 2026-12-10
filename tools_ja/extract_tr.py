# 訳す文章を取り出して、tr/src/<組>_NNN.txt に分ける
#   python3 -I tools_ja/extract_tr.py <expansion 1.17.2>
# 組：
#   jo  … Journey で書かれた文章（expansion にも FireRed にもない）
#   map … expansion の FRLG マップの文章（Journey が FireRed から書きかえたもの）
#   sys … expansion のプログラム・共通スクリプトの文章（戦闘・メニューなど）
#   fr  … 英語版 FireRed と同じ文章（日本版 FireRed の文章を使えるか、あとで調べる）
# 訳さないもの：名前・説明（names_dict.json で済み）、エメラルドのマップの文章、
#   エメラルド専用の機能の文章（下の SKIP_FILES）、デバッグ用の文章
# 同じ英語は1回だけ出す。訳は tr/ja/<同じ名前>.txt に書く（書き方は TRANSLATION_JP.md）
import os, sys, re, json, glob, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from charmap import dec

ROOT = os.path.join(HERE, '..')
# 取り出す ROM（環境変数 JOURNEY_SRC で別の版を指定できる。なしなら roms/journey.gba）
JSRC = os.environ.get('JOURNEY_SRC') or os.path.join(ROOT, 'roms', 'journey.gba')
E = sys.argv[1]
SKIP_FILES = {
    'match_call.inc', 'tv.inc', 'apprentice.inc', 'trainers.inc', 'mauville_man.inc', 'pokemon_news.inc',
    'contest_hall.inc', 'lilycove_lady.inc', 'battle_tent.inc', 'profile_man.inc', 'lottery_corner.inc',
    'secret_base_trainers.inc', 'event_ticket_1.inc', 'event_ticket_2.inc', 'shoal_cave.inc', 'blend_master.inc',
    'berry_blender.inc', 'battle_frontier.inc', 'secret_base.inc', 'shared_secret_base.inc', 'check_furniture.inc',
    'mystery_event_club.inc', 'debug.inc',
}
SKIP_SRC = {'debug.c', 'battle_debug.c', 'contest.c', 'contest_painting.c', 'battle_dome.c', 'frontier_util.c',
            'berry_fix_program.c', 'roulette.c', 'berry_blender.c', 'slot_machine.c', 'pokenav_match_call_data.c',
            'pokenav_menu_handler_gfx.c', 'pokenav_main_menu.c', 'pokenav_match_call_gfx.c', 'pokenav_list.c',
            'pokenav_match_call_list.c', 'pokenav_ribbons_summary.c', 'match_call.c', 'tv.c', 'trainer_tower_sets.c'}


def nk(s):
    s = s.lower().replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'\\[nlp]|\s|\{[^}]*\}|\$', '', s)


def src_strings(files):
    out = {}
    for f in files:
        txt = open(f, encoding='utf-8', errors='ignore').read()
        for m in re.finditer(r'((?:\s*\.string\s+"(?:[^"\\]|\\.)*"\s*)+)', txt):
            s = ''.join(re.findall(r'\.string\s+"((?:[^"\\]|\\.)*)"', m.group(1)))
            out.setdefault(nk(s), f)
        for m in re.finditer(r'(?:_\(|COMPOUND_STRING\()\s*((?:"(?:[^"\\]|\\.)*"\s*)+)\)', txt):
            s = ''.join(re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(1)))
            out.setdefault(nk(s), f)
    return out


def rom_strings(path):
    from romscan import find_refs
    d = open(path, 'rb').read()
    out = {}
    for t in find_refs(d):
        e = d.find(b'\xff', t, t + 4000)
        if e - t < 2:
            continue
        s = d[t:e]
        if sum(1 for b in s if 0xBB <= b <= 0xEE) >= 2:
            out[t] = dec(s)
    return out


def looks_text(s):
    """ゴミ（たまたま FF で終わるデータ）を外す"""
    if s.startswith(' ' * 7):
        return False        # 0 で埋まったデータ（画像など）の続き。空白（00）が文字に見えるだけ
    t = re.sub(r'\{[^}]*\}|\\[nlp]', ' ', s)
    if not t.strip():
        return False
    if re.search(r'[\u3040-\u30ff]', t):          # 英語の文章にかなは出ない
        return False
    good = sum(c.isascii() and (c.isalnum() or c in " .,!?'-:;/()&%+=#$") or c in 'é’‘“”…×♂♀·' for c in t)
    if good / len(t) < 0.95:
        return False
    words = re.findall(r'[A-Za-z]{3,}', t)
    if not words:
        # 「No」「On」のような短い1語（メニューの項目）
        return bool(re.fullmatch(r'\s*[A-Z][a-z]{1,2}[.!?]?\s*', t)) and t.strip() not in ('Ab', 'Cd')
    if len(t.strip()) < 8 and not re.fullmatch(r"[A-Z]?[a-zé’'.!?: 0-9-]+|[A-Z0-9 .’'!?:-]+", t.strip()):
        return False
    return True


from romscan import starts_text


def main():
    maps = glob.glob(E + '/data/maps/**/*.inc', recursive=True)
    em_maps = src_strings([f for f in maps if '_Frlg' not in f])
    fr_maps = src_strings([f for f in maps if '_Frlg' in f])
    other = src_strings(glob.glob(E + '/data/**/*.inc', recursive=True) + glob.glob(E + '/data/**/*.s', recursive=True)
                        + glob.glob(E + '/src/**/*.c', recursive=True) + glob.glob(E + '/src/**/*.h', recursive=True))
    names = set()
    D = json.load(open(os.path.join(ROOT, 'work', 'names_dict.json')))
    for k in D:
        names |= {nk(e) for e in D[k]}
    X = json.load(open(os.path.join(ROOT, 'tr', 'names_extra.json')))
    for k in X:
        names |= {nk(e) for e in X[k]}
    us = {nk(s) for s in rom_strings(os.path.join(ROOT, 'roms', 'fr_us.gba')).values()}
    J = rom_strings(JSRC)
    groups = {'jo': {}, 'map': {}, 'sys': {}, 'fr': {}}
    skipped = 0
    d = open(JSRC, 'rb').read()
    em_all = '\x00'.join(em_maps) + '\x00' + '\x00'.join(k for k, f in other.items()
                                                          if os.path.basename(f) in SKIP_FILES | SKIP_SRC)
    for t in sorted(J):
        s = J[t]
        if not looks_text(s):
            continue
        # 文章の始まりかどうかは romscan.find_refs で調べ済み。
        # ただし前のバイトが文字なら、文の途中をたまたま指しているだけ
        if 0xA1 <= d[t - 1] <= 0xEE:       # 前が文字（単語の途中）
            continue
        k = nk(s)
        if len(k) >= 15 and k not in us and k not in fr_maps and k not in other and k in em_all:
            skipped += len(s)                # エメラルドの文章を少し変えたもの
            continue
        if k in names and '{' not in s:
            continue
        if k in us:
            g = 'fr'
        elif k in fr_maps:
            g = 'map'
        elif k in em_maps:
            skipped += len(s)
            continue
        elif k in other:
            f = os.path.basename(other[k])
            if f in SKIP_FILES or f in SKIP_SRC:
                skipped += len(s)
                continue
            g = 'sys'
        else:
            g = 'jo'
        groups[g].setdefault(s, t)
    out_dir = os.path.join(ROOT, 'tr', 'src')
    os.makedirs(out_dir, exist_ok=True)
    for f in glob.glob(os.path.join(out_dir, '*.txt')):
        os.remove(f)
    total = 0
    for g, ss in groups.items():
        items = sorted(ss.items(), key=lambda x: x[1])
        chunk, size, no = [], 0, 1
        for s, t in items + [(None, None)]:
            if s is None or size + len(s) > 9000:
                if chunk:
                    with open(os.path.join(out_dir, '%s_%03d.txt' % (g, no)), 'w', encoding='utf-8') as f:
                        for cs, ct in chunk:
                            f.write('@@ %07X\n%s\n\n' % (ct, cs))
                    no += 1
                chunk, size = [], 0
                if s is None:
                    break
            chunk.append((s, t))
            size += len(s)
        total += sum(len(s) for s in ss)
        print(g, len(ss), '件', sum(len(s) for s in ss), '文字', no - 1, 'ファイル')
    print('合計', total, '文字、訳さないもの', skipped, '文字')


if __name__ == '__main__':
    main()
