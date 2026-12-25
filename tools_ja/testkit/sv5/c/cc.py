import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import subprocess,sys,re
sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from asm import assemble
def c_to_asm(path, syms={}):
    s=subprocess.run(['clang','--target=armv4t-none-eabi','-mthumb','-Os','-mlong-calls','-ffreestanding','-fno-builtin',
        '-fomit-frame-pointer','-fno-unwind-tables','-fno-asynchronous-unwind-tables','-fno-exceptions','-S',path,'-o','-'],
        check=True,capture_output=True,text=True).stdout
    keep=[]
    for l in s.split('\n'):
        t=l.strip()
        if t.startswith(('.file','.ident','.addrsig','.section','.eabi_attribute','.cpu','.syntax','.fpu','.arch')): continue
        keep.append(l)
    pre=''.join('.set %s, 0x%X\n'%(k,v) for k,v in syms.items())
    return pre+'\n'.join(keep)
def syms_of(asm_bytes_off, asm_text):
    pass
if __name__=='__main__':
    a=c_to_asm(sys.argv[1]); b=assemble(a,0x1FF8000); print(len(b))
