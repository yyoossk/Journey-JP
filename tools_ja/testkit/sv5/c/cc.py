import subprocess,sys,re
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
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
