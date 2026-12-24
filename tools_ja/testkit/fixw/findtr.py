"""python3 findtr.py 'EN snippet' ...  → tr の 日本語の行（ファイル:行番号）"""
import sys, glob, os
R = '/home/claude/Journey-JP/tr/'
for q in sys.argv[1:]:
    hit = False
    for f in sorted(glob.glob(R + 'src/*.txt')):
        L = open(f, encoding='utf-8').read().split('\n')
        J = open(R + 'ja/' + os.path.basename(f), encoding='utf-8').read().split('\n')
        for i, l in enumerate(L):
            if q in l and i < len(J):
                print('%s:%d\n  EN %s\n  JP %s' % ('ja/' + os.path.basename(f), i + 1, l[:150], J[i][:200])); hit = True
    for f in glob.glob(R + 'manual*.txt'):
        L = open(f, encoding='utf-8').read().split('\n')
        for i, l in enumerate(L):
            if l.startswith('@@ ') and q in l:
                print('%s:%d\n  EN %s\n  JP %s' % (os.path.basename(f), i + 2, l[:150], L[i + 1][:200])); hit = True
    if not hit: print('なし:', q)
