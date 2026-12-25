import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import pickle,sys,numpy as np
sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
import reclaim
z=pickle.load(open(f'{JJP_SCR}/sp/dump.pkl','rb'))
class Rr: pass
r=Rr(); r.d=bytearray(z['d']); r.src=open(f'{JJP_ROOT}/roms/journey_v104.gba','rb').read()
class T: pass
tw=T(); tw.refs=z['refs']; tw.done=dict(z['done']); tw.protect=z['protect']
avoid=[(0,0x2DD508),(0x1FF0400,0x2000000),(0x11E47A8,0x1235FB8),(0x1FF03BC,0x1FF03DC)]
ur=[(0x2DD508,0x49D5E8),(0x11E47A8,0x11FCA17),(0x1FF0400,0x1FF6690)]
iv,st0=reclaim.collect(r,tw,0x2DD508,avoid,ur) if 0 else (z['iv'],None)
nf,pk,st=reclaim.repack(r,tw,iv,0x2DD508,avoid,ur,0x2DD508,0x49D5E8)
print(st)
