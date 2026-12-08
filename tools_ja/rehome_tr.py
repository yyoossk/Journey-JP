# extract_tr.py で tr/src を作り直して、ファイルの区切りがずれたときに、
# tr/ja の訳を原文と同じファイル・同じ順番に入れ直す
import os, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from check_tr import read_tr

ROOT = os.path.join(HERE, '..')
ja = {}
for f in sorted(glob.glob(os.path.join(ROOT, 'tr', 'ja', '*.txt'))):
    ja.update(read_tr(f))
used = set()
srcs = {os.path.basename(p) for p in glob.glob(os.path.join(ROOT, 'tr', 'src', '*.txt'))}
for p in glob.glob(os.path.join(ROOT, 'tr', 'ja', '*.txt')):
    if os.path.basename(p) not in srcs:
        os.remove(p)          # 原文のファイルがなくなったもの（中身は ja に読みこみ済み）
for sp in sorted(glob.glob(os.path.join(ROOT, 'tr', 'src', '*.txt'))):
    src = read_tr(sp)
    with open(os.path.join(ROOT, 'tr', 'ja', os.path.basename(sp)), 'w', encoding='utf-8') as f:
        for k in src:
            if k in ja:
                f.write('@@ %s\n%s\n\n' % (k, ja[k]))
                used.add(k)
left = set(ja) - used
print('入れ直した', len(used), '原文にない訳', len(left), sorted(left)[:20])
