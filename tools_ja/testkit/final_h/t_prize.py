"""python3 t_prize.py ROM : ゲームコーナーの けいひん こうかんじょ・くじ 4 台（gt/one.py を使う。work/scratch/gt/prize0.ss から 入りなおす）"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/gt'); from one import *
from PIL import Image
rom=sys.argv[1]; OUT=f'{JJP_SCR}/final_h/gt'
o=One(rom,f'{JJP_SCR}/gt/prize0.ss',OUT)
o.walkto((14,20)); o.g.hold('down'); o.g.run(60); o.g.hold('none'); o.g.run(120)
o.g.hold('up'); o.g.run(40); o.g.hold('none'); o.g.run(150)
print(o.walkto((13,13)), o.pos()); o.face('down'); o.g.save_state(OUT+'/P.ss')
G=[]
for m,x in ((1,13),(2,14),(3,15),(4,16)):
    print(o.walkto((x,12)), o.pos()); o.face('up'); o.g.save_state(OUT+'/G%d.ss'%m); G.append(OUT+'/G%d.ss'%m)
shots=[]
def sh(n): f='%s/%s.png'%(OUT,n); o.g.shot(f); shots.append(f)
# けいひん：売り場ごとに 入って 下へ 全部
for sec in range(3):
    o.g.load_state(OUT+'/P.ss'); o.g.hold('none')
    for k in range(3): o.press('a',60)
    for k in range(sec): o.press('down',20)
    sh('p%d_sec'%sec); o.press('a',60); sh('p%d_list'%sec)
    for k in range(22): o.press('down',25); sh('p%d_d%02d'%(sec,k))
    o.press('b',60); sh('p%d_back'%sec)
for m,st in enumerate(G):
    o.g.load_state(st); o.g.hold('none')
    for k in range(5): o.press('a',60); sh('g%d_%d'%(m+1,k))
cols=8; W,H=240,160
im=Image.new('RGB',(W*cols,H*((len(shots)+cols-1)//cols)))
for i,f in enumerate(shots): im.paste(Image.open(f),((i%cols)*W,(i//cols)*H))
im.save(OUT+'/sheet.png'); print(len(shots))
