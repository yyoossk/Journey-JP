import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/gt'); from one import *
def setbet(o, digits):
    for i,dg in enumerate(reversed(digits)):
        for _ in range(dg): o.press('up',12)
        o.press('left',12)
def party(o):
    cnt=o.g.r8(0x2000058) if False else None
    return [o.g.r16(0x2005564+100*i+0x20) for i in range(6)]
if __name__=='__main__':
    st, digits, out = sys.argv[1], [int(c) for c in sys.argv[2]], sys.argv[3]
    o=One(f'{JJP_SCR}/gacha.gba', st, out)
    setbet(o,digits); o.snap('bet')
    c0=o.coins()
    o.press('a',30)
    for k in range(24): o.g.run(40); o.snap('d%02d'%k)
    print('coins',c0,'->',o.coins())
    o.g.save_state(out+'/end.ss')
