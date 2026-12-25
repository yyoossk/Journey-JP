import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import re,sys
exec(open('clean2.py').read().split('res=[]')[0].split("r4=open")[0])
OK=set("’‘“”…éÉ♂♀¥")
tok=re.compile(r'\{[0-9A-F ]+\}|\\[npl]|.',re.S)
def suffix(t):
    parts=tok.findall(t); i=len(parts)
    while i>0:
        p=parts[i-1]
        if len(p)>1 or (p.isascii() and p.isprintable()) or p in OK: i-=1
        else: break
    s=''.join(parts[i:]).lstrip()
    m=re.search(r'[A-Z0-9“‘{]',s)
    return s[m.start():] if m else ''
def load(f):
    out={}
    for l in open(f):
        a,t=l.rstrip('\n').split('\t',1); s=suffix(t)
        if sum(c.isalpha() for c in s)>=4 and not re.search(r'(.)\1{6,}',s): out.setdefault(s,a)
    return out
N=load('pnew.txt'); G=load('pgone.txt')
# also must not be suffix of any old string at all: compare to full v104 strings
import sys
sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from charmap import dec
def allstr(path,hi):
    d=open(path,'rb').read(); S=[]
    for p in d[0x200000:hi].split(b'\xff'):
        if 2<=len(p)<=4000:
            try: S.append(dec(p))
            except: pass
    return '\x00'+'\x00'.join(S)+'\x00'
B4=allstr(f'{JJP_ROOT}/roms/journey_v104.gba',0x1ff03dc)
B5=allstr(f'{JJP_ROOT}/roms/journey_v105.gba',0x1f2e4a8)
newl=sorted((int(a,16),s) for s,a in N.items() if (s+'\x00') not in B4)
gonel=sorted((int(a,16),s) for s,a in G.items() if (s+'\x00') not in B5)
with open('text_new.txt','w') as f:
    for a,s in newl: f.write('0x%X\t%s\n'%(a,s))
with open('text_gone.txt','w') as f:
    for a,s in gonel: f.write('0x%X\t%s\n'%(a,s))
print(len(newl),len(gonel))
