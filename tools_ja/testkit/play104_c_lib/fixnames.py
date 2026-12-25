# EN の state のてもちの名前を英語の種族名に（ROM の種族表から）
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, re; sys.path.insert(0,f'{JJP_TK}/play104_c_lib'); sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from d import *; from party import *
import charmap
d=open(EN,'rb').read()
def find_info():
    b=charmap.enc('Bulbasaur',jp=False)+b'\xff'
    i=d.find(b'\x00'+b)  # unknown alignment
    hits=[m.start() for m in re.finditer(re.escape(b),d)]
    for h in hits:
        iv=h+0x108
        if d[iv:iv+7]==charmap.enc('Ivysaur',jp=False): return h-0x2C-0x108
    raise SystemExit('no info %s'%hits)
INFO=find_info()
def name(sp): return d[INFO+0x108*sp+0x2C:INFO+0x108*sp+0x2C+13].split(b'\xff')[0][:10]
if __name__=='__main__':
    print(hex(INFO), name(150))
    g=GBA(EN); g.load_state(sys.argv[1])
    p=g.read(PARTY,600,tmp=f'{JJP_SCR}/play104_c/_fx.bin')
    for i in range(6):
        sp,_=decode(p[100*i:100*i+100])
        if not sp: continue
        n=(name(sp)+b'\xff'*10)[:10]
        for k,c in enumerate(n): g.w8(PARTY+100*i+8+k,c)
        g.w8(PARTY+100*i+0x12,2)
    g.save_state(sys.argv[2] if len(sys.argv)>2 else sys.argv[1])
