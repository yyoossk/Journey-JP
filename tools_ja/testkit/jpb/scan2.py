import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import struct,sys,glob,re
sys.path.insert(0,f'{JJP_ROOT}/tools_ja'); import charmap
rom=sys.argv[1]; trdir=sys.argv[2]; end=0x400000
d=open(rom,'rb').read()
keys=set()
for f in glob.glob(trdir+'/*.txt'):
    for m in re.finditer(r'^@@ ([0-9A-F]+)',open(f,encoding='utf-8').read(),re.M): keys.add(int(m.group(1),16))
hits=[]
for a in range(0,end-2,2):
    h=d[a]|d[a+1]<<8
    if h&0xF800!=0x4800: continue
    lit=((a+4)&~3)+(h&0xFF)*4
    if lit+4>len(d): continue
    p=struct.unpack_from('<I',d,lit)[0]-0x8000000
    if p not in keys or d[p+1]==0xFF: continue
    c=d[p]
    for k in range(-4,5):
        b=a+2*k; x=d[b]|d[b+1]<<8
        if x&0xF800==0x2000 and x&0xFF==c:
            hits.append((b,a,p)); break
for b,a,p in hits:
    print('movs %X ldr %X str %X %s'%(b,a,p,charmap.dec(d[p:p+30])))
