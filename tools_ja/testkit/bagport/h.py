import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct, subprocess, tempfile, os, re
sys.path.insert(0, f'{JJP_ROOT}/tools_ja')
O = open(f'{JJP_ROOT}/roms/journey.gba','rb').read()
N = open(f'{JJP_ROOT}/roms/journey_v104.gba','rb').read()
from charmap import enc, dec
def dis(d, a, n):
    b = d[a:a+n]
    with tempfile.TemporaryDirectory() as t:
        p, o = t+'/a.bin', t+'/a.o'
        open(p,'wb').write(b)
        subprocess.run(['llvm-objcopy','-I','binary','-O','elf32-littlearm',p,o],check=True)
        out = subprocess.run(['llvm-objdump','-D','--triple=thumbv4t-none-eabi','--print-imm-hex','-j','.data','--adjust-vma=0x%X'%(0x08000000+a),o],capture_output=True,text=True).stdout
    return '\n'.join(l for l in out.split('\n') if re.match(r'\s*[0-9a-f]+:', l))
def findall(d, b, align=1):
    r=[];k=d.find(b)
    while k>=0:
        if k%align==0: r.append(k)
        k=d.find(b,k+1)
    return r
def xrefs(d, off, base=0x08000000):
    return findall(d, struct.pack('<I', base+off), 4)
def u32(d,o): return struct.unpack_from('<I',d,o)[0]
def s(d,o,n=40):
    e=d.find(b'\xff',o,o+200); return dec(d[o:e]) if e>=0 else None
def bl_targets(d, start, end):
    r=[]
    for a in range(start, end-2, 2):
        h1=struct.unpack_from('<H',d,a)[0]; h2=struct.unpack_from('<H',d,a+2)[0]
        if h1>>11==0x1E and h2>>11==0x1F:
            off=((h1&0x7FF)<<12)|((h2&0x7FF)<<1)
            if off&0x400000: off-=0x800000
            r.append((a, a+4+off))
    return r
def callers(d, tgt, start=0, end=0x2B0000):
    return [a for a,t in bl_targets(d,start,end) if t==tgt]
