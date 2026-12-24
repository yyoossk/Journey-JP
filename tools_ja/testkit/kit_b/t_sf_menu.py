# サファリの 中で STARTメニューを 開く（Journey に のこりの 歩数・ボールの まどが あるか）。sf3＝サファリに 入った ところ
from f import *
vers = tuple(sys.argv[1].split(',')) if len(sys.argv) > 1 else ('jb', 'e5')
m = M('sf3', vers, 'sfm')
print(m.loc())
m.keys('. HU16 . S W60 . B W40 HL16 .')
for t in m.vers: print(t, 'safari?', m.getvar(t, 0x4000) if False else '')
m.flush('sf_menu', len(vers))
