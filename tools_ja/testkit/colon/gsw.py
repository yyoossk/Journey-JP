import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,os; sys.path.insert(0,f'{JJP_TK}/colon/lib'); from j import *
sys.path.insert(0,f'{JJP_ROOT}/tools_ja'); from charmap import enc
j=J(f'{JJP_SCR}/colon/s/gc_colon.ss')
BUF=0x0203F000
def gsw(font,s,ls=0):
    b=enc(s)+b'\xff'
    for i,x in enumerate(b): j.g.w8(BUF+i,x)
    r=int(j.g.call(0x08275225,font,BUF,ls).split()[0],16)
    return r
for s in ['ピ',':','ピンボール ニャース','ピンボール: ニャース','ピンボール:: パウワウ','ピンボール ディグダ:','ピンボール 1234ab','1','a',' ']:
    print(s,[gsw(f,s) for f in (0,1,2,7,8,10,11,12,13,14,15,16)])
print('ls=-1')
for s in ['ピ','ピピ',':','::','1','11']:
    print(s,[gsw(f,s,0xFFFF) for f in (0,1,2,7,8,10,11,12,13,14,15,16)])
