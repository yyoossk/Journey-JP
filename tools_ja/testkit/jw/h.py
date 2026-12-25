import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct,subprocess
sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
O=open(f'{JJP_ROOT}/roms/journey.gba','rb').read()
N=open(f'{JJP_ROOT}/roms/journey_v104.gba','rb').read()
def find_all(d,b,step=1):
    out=[];i=d.find(b)
    while i>=0:
        if i%step==0: out.append(i)
        i=d.find(b,i+1)
    return out
def ptrs(d,off): return find_all(d,struct.pack('<I',0x08000000+off),4)
def dis(d,a,n):
    import tempfile,os,re
    with tempfile.TemporaryDirectory() as t:
        b,o=t+'/a.bin',t+'/a.o'; open(b,'wb').write(d[a:a+n])
        subprocess.run(['llvm-objcopy','-I','binary','-O','elf32-littlearm',b,o],check=True)
        out=subprocess.run(['llvm-objdump','-D','--triple=thumbv4t-none-eabi','--print-imm-hex','-j','.data','--adjust-vma=0x%X'%(0x08000000+a),o],capture_output=True,text=True).stdout
    return '\n'.join(l for l in out.split('\n') if re.match(r'\s*[0-9a-f]+:',l))
