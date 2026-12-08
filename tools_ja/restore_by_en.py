# git の前の版（HEAD）の tr/src・tr/ja から 英語→日本語 を作り、
# いまの tr/src で訳のない場所に、同じ英語の訳を入れる（取り出し直しで場所が変わったとき用）
import os, sys, glob, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from check_tr import read_tr

ROOT = os.path.join(HERE, '..')
rev = sys.argv[1] if len(sys.argv) > 1 else 'HEAD'


def git_files(prefix):
    out = subprocess.run(['git', '-C', ROOT, 'ls-tree', '--name-only', rev, prefix], capture_output=True, text=True).stdout
    return [l for l in out.split('\n') if l.endswith('.txt')]


def parse(text):
    out, key = {}, None
    for line in text.split('\n'):
        if line.startswith('@@ '):
            key = line[3:].strip()
        elif key is not None and line.strip():
            out[key] = line
            key = None
    return out


en2ja = {}
for p in git_files('tr/ja/'):
    name = os.path.basename(p)
    ja = parse(subprocess.run(['git', '-C', ROOT, 'show', '%s:%s' % (rev, p)], capture_output=True, text=True).stdout)
    src = parse(subprocess.run(['git', '-C', ROOT, 'show', '%s:tr/src/%s' % (rev, name)], capture_output=True, text=True).stdout)
    for k, j in ja.items():
        if k in src:
            en2ja.setdefault(src[k], j)
n = 0
for sp in sorted(glob.glob(os.path.join(ROOT, 'tr', 'src', '*.txt'))):
    src = read_tr(sp)
    jp_path = os.path.join(ROOT, 'tr', 'ja', os.path.basename(sp))
    ja = read_tr(jp_path) if os.path.exists(jp_path) else {}
    add = {k: en2ja[s] for k, s in src.items() if k not in ja and s in en2ja}
    if add:
        ja.update(add)
        n += len(add)
        with open(jp_path, 'w', encoding='utf-8') as f:
            for k in src:
                if k in ja:
                    f.write('@@ %s\n%s\n\n' % (k, ja[k]))
print('英語で引き直して入れた', n)
