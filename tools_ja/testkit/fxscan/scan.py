import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import struct,sys,re,collections
sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from charmap import dec, decj
R=0x08000000
src=open(f'{JJP_ROOT}/roms/journey_v104.gba','rb').read()
d=open(sys.argv[1] if len(sys.argv)>1 else f'{JJP_SCR}/fx2.gba','rb').read()
def u32(b,o): return struct.unpack_from('<I',b,o)[0]
def txt(b,p):
    if not (R<=p<R+len(b)): return None
    t=p-R; f=decj if b is d else dec; return f(b[t:t+600].split(b'\xff')[0])
def inl(b,o,n): f=decj if b is d else dec; return f(b[o:o+n].split(b'\xff')[0])
LAT=re.compile(r'[A-Za-z]{2,}')
def eng(s):
    if s is None: return False
    s2=re.sub(r'\{[^}]*\}','',s).replace('\\n',' ').replace('\\l',' ').replace('\\p',' ')
    s2=re.sub(r'(HP|PP|DNA|AR|GS|XS|XL|DD)','',s2)
    return bool(LAT.search(s2))
# items table in built
ITEMS=0x8C8524
ref=[i for i in range(0,0x2E0000,4) if u32(src,i)==R+ITEMS][0]
NI=u32(d,ref)-R
rows=[]
for i in range(1016):
    o=NI+0x30*i; so=ITEMS+0x30*i
    rows.append(('item',i,txt(src,u32(src,so+0x14)) if i<984 else None,txt(d,u32(d,o+0x14)),txt(src,u32(src,so+0xC)) if i<984 else None,txt(d,u32(d,o+0xC))))
MV=0x96F6C0
for i in range(1000):
    o=MV+0x40*i
    p=u32(src,o)
    if not(R<p<R+len(src)): break
    rows.append(('move',i,txt(src,p),txt(d,u32(d,o)),txt(src,u32(src,o+4)),txt(d,u32(d,o+4))))
A=0xF70EC8-0x1C
for i in range(1,320):
    o=A+0x1C*i
    rows.append(('abil',i,inl(src,o,17),inl(d,o,17),txt(src,u32(src,o+0x14)),txt(d,u32(d,o+0x14))))
S=0x9C53AC-0x2C-0x108
for i in range(1,1573):
    o=S+0x108*i
    rows.append(('spec',i,inl(src,o+0x2C,13),inl(d,o+0x2C,13),txt(src,u32(src,o+0x4C)),txt(d,u32(d,o+0x4C))))
    rows.append(('cat',i,inl(src,o+0x1F,13),inl(d,o+0x1F,13),None,None))
for k in range(0x52F008,0x52F7D8,0x10):
    rows.append(('cls',k,inl(src,k,13),inl(d,k,13),None,None))
import pickle; pickle.dump(rows,open(f'{JJP_SCR}/fxscan/rows.pkl','wb'))
mode=sys.argv[2] if len(sys.argv)>2 else 'eng'
if mode=='eng':
    for kind,i,en,jp,ed,jd in rows:
        if eng(jp): print('NAME',kind,i,repr(jp))
        if eng(jd): print('DESC',kind,i,repr(jp),repr(jd[:80]))
else:
    by=collections.defaultdict(set)
    for kind,i,en,jp,ed,jd in rows:
        if kind=='cat': continue
        if jp and en and jp!=en: by[(kind,jp)].add(en)
    for (kind,jp),ens in sorted(by.items()):
        ens2={e.lower() for e in ens}
        if len(ens2)>1: print(kind,jp,sorted(ens))
