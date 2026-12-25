import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,re
sys.path.insert(0,f'{JJP_ROOT}/tools_ja'); from charmap import dec
E_=open('roms/journey_v104.gba','rb').read(); J_=open(sys.argv[1],'rb').read()
TXT=set(range(0xBB,0xEF))|{0x00,0xAB,0xAC,0xAD,0xAE,0xB0,0xB1,0xB2,0xB3,0xB4,0xB8,0xBA,0xF0,0xFE,0xFA,0xFB,0xFD,0xFC,0x1B}|set(range(0xA1,0xAB))
o=0xFA0000
while o<0xFB8000:
    j=E_.index(b'\xff',o)
    # walk back from j over text-ish bytes
    s=j
    while s>o and (E_[s-1] in TXT or (s>=o+2 and E_[s-2] in (0xFD,0xFC) and E_[s-1]<0x20)): s-=1
    # trim leading spaces/punct to first capital letter
    while s<j and not (0xBB<=E_[s]<=0xD4 or E_[s]==0xFD): s+=1
    seg=E_[s:j]
    if s>o and E_[s-1]!=0xFF and len(seg)>=4 and J_[s:j+1]==E_[s:j+1] and re.search('[a-z]{3}',dec(seg)):
        print(hex(s),repr(dec(seg)))
    o=j+1
