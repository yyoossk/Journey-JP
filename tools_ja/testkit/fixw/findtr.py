"""python3 findtr.py 'EN snippet' ...  → tr の 日本語の行（ファイル:行番号）"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, glob, os
R = f'{JJP_ROOT}/tr/'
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
