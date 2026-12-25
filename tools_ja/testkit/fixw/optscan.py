import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, hashlib; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
from PIL import Image
rom, st, tag = sys.argv[1], sys.argv[2], sys.argv[3]
g=GBA(rom); g.load_state(st)
def shot():
    g.shot(f'{JJP_SCR}/fixw/_o_%s.png'%tag+''); return Image.open(f'{JJP_SCR}/fixw/_o_%s.png'%tag+'').copy()
def p(k,n=14): g.press(k,6,n); g.run(6)
crops=[]
for page in range(3):
    for row in range(12):
        base=shot(); seen=[hashlib.md5(base.tobytes()).hexdigest()]
        imgs=[base]
        for v in range(8):
            p('right'); im=shot(); h=hashlib.md5(im.tobytes()).hexdigest()
            if h==seen[0]: break
            seen.append(h); imgs.append(im)
        crops.append((page,row,imgs))
        p('down')
    p('r',30); g.run(30)
    for _ in range(12): p('up')
g.close()
# 一覧（選んでいる行の帯だけを 切り出す：帯の y を 色で さがす）
out=[]
for page,row,imgs in crops:
    # 選ばれた行 = 青い帯。x=60 の列で 青い所
    im=imgs[0].convert('RGB'); ys=[y for y in range(10,150) if im.getpixel((60,y))[2]>200 and im.getpixel((60,y))[0]<120]
    if not ys: continue
    y0=min(ys)
    out.append([i.crop((0,y0-2,240,y0+14)) for i in imgs])
W=240*8; H=16*len(out)
sheet=Image.new('RGB',(W,H),(255,0,255))
for r,row in enumerate(out):
    for c,im in enumerate(row[:8]): sheet.paste(im,(c*240,r*16))
sheet.save(f'{JJP_SCR}/fixw/optsheet_%s.png'%tag); print(len(out))
