# サファリで 歩数の きまりが あるか：sf3 から 左右に 行ったり来たり 700 歩 歩いて、まだ サファリに いるか・STARTメニューの ボール
from f import *
m = M('sf3', ('jb',), 'sfs')
g = m.G['jb']
x0 = m.loc()['jb']
n = 0
for i in range(70):
    for d in ('left', 'right'):
        g.hold(d); g.run(16 * 5); g.hold('none'); g.run(4)
        n += 5
    if not m.in_ow('jb'):
        g.run(200); print('in_ow でない', i)
        if not m.in_ow('jb'): break
print('歩いた（めやす）', n, 'まえ', x0, 'あと', m.loc()['jb'])
m.keys('W60 . S W60 .')
m.flush('sf_steps', 1)
