import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,os; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from fa import big
pre=sys.argv[1]; cols=int(sys.argv[2]) if len(sys.argv)>2 else 4; sc=int(sys.argv[3]) if len(sys.argv)>3 else 1
vs=(sys.argv[4] if len(sys.argv)>4 else 'en,jp').split(',')
fs=[]; i=0
while True:
    L=[f'{JJP_SCR}/final_a/shots/%s%02d_%s.png'%(pre,i,v) for v in vs]
    ex=[f for f in L if os.path.exists(f)]
    if not ex: break
    fs+=[f if os.path.exists(f) else ex[0] for f in L]; i+=1
big(fs,f'{JJP_SCR}/final_a/pairs/_%s.png'%pre,cols,sc); print(i)
