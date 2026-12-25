import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/play104_c_lib')
from nav2 import *
D=Dual(state=sys.argv[1],tag='e4')
names=sys.argv[3].split(',')
for nm in names:
    print('room',nm,D.loc(),flush=True)
    print(goto(D,(12,11),maxit=40),flush=True)
    sh2(face_talk(D,'up',4,'heal_'+nm),'heal_'+nm); clear(D)
    print(goto(D,(13,13),maxit=40),flush=True)
    print(talkfight(D,'up',nm),flush=True)
    clear(D,8)
    D.save(f'{JJP_SCR}/play104_c/ss/after_'+nm)
    print(goto(D,(13,10),maxit=40), go_up_until_map(D),flush=True)
    D.run(100); D.shot('enter_after_'+nm)
D.save(sys.argv[2])
print('end',D.loc(),flush=True)
