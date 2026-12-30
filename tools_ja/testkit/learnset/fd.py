# final_d/f.py（ステートを ならべて 動かす 土台）に、直す 前の 日本語版（old：work/scratch/jp_v102.gba）を 足して 使う
import os, sys, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'final_d'))
import f as F
from lib import JJP_SCR, V as LV
F.V['old'] = dict(F.V['jp'], rom=LV['old']['rom'])
F.V['jp'] = dict(F.V['jp'], rom=LV['jp']['rom'])
SS = JJP_SCR + '/learnset/ss'
os.makedirs(SS, exist_ok=True)
F.SS = SS
F.SH = JJP_SCR + '/learnset/shots'
os.makedirs(F.SH, exist_ok=True)


def need(st):
    """final_d/ss の ステートを learnset/ss に 写す（old は jp の ステートを 使う）"""
    for t in ('jp', 'e4', 'e5'):
        a = '%s/final_d/ss/%s_%s.ss' % (JJP_SCR, st, t)
        if os.path.exists(a) and not os.path.exists('%s/%s_%s.ss' % (SS, st, t)):
            shutil.copy(a, '%s/%s_%s.ss' % (SS, st, t))
    a = '%s/final_d/ss/%s_jp.ss' % (JJP_SCR, st)
    if not os.path.exists('%s/%s_old.ss' % (SS, st)):
        shutil.copy(a, '%s/%s_old.ss' % (SS, st))
