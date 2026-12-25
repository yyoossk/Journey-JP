import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,re
sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from charmap import dec
r4=open(f'{JJP_ROOT}/roms/journey_v104.gba','rb').read()
S4=set()
for p in r4[0x200000:0x1ff03dc].split(b'\xff'):
    if 2<=len(p)<=3000:
        try: S4.add(dec(p))
        except: pass
blob='\x00'+'\x00'.join(S4)+'\x00'
OK=set("’‘“”…éÉ♂♀¥")
tok=re.compile(r'\{[0-9A-F ]+\}|\\[npl]|.',re.S)
def suffix(t):
    parts=tok.findall(t)
    i=len(parts)
    while i>0:
        p=parts[i-1]
        if len(p)>1 or p.isascii() and (p.isprintable()) or p in OK: i-=1
        else: break
    s=''.join(parts[i:]).lstrip()
    m=re.search(r'[A-Z0-9“‘{]',s)
    return s[m.start():] if m else ''
res=[]
for line in open('new.txt'):
    a,t=line.rstrip('\n').split('\t',1)
    s=suffix(t)
    letters=sum(c.isalpha() for c in s)
    if letters<4: continue
    if re.fullmatch(r'[A-Za-z]{1,6}',s) and not s[0].isupper(): continue
    if (s+'\x00') in blob: continue
    if re.search(r'(.)\1{6,}',s): continue
    res.append((int(a,16),s))
for a,s in res: print('0x%X\t%s'%(a,s))
