import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from f import *
m=M('ng4',('jp','e5'),'ng5')
def isred(f):
    im=Image.open(f).convert('RGB').crop((20,20,100,100))
    return sum(1 for p in im.getdata() if p==(189,57,66))>20
for t,g in m.G.items():
    for i in range(10):
        f=f'{JJP_SCR}/final_d/_red_%s.png'%t; g.shot(f)
        if isred(f): break
        g.press('a',6,20); g.run(40)
    print(t,'red',i)
m.keys('D*4 A*6 W30')
m.keys('S A*12'); m.keys('S A*30'); m.keys('B*3 S A*30 W60 .')
print({t:hex(m.cb2(t)) for t in m.G})
m.flush('ng5',2); m.save('ng5')
