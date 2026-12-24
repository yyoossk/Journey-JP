import subprocess,sys
rom=sys.argv[1]
for a in sys.argv[2:]:
    a=int(a,16)
    out=subprocess.run(['python3','/home/claude/Journey-JP/tools_ja/disasm.py',rom,'%x'%(a-10),'1a'],capture_output=True,text=True).stdout
    print('==',hex(a)); print('\n'.join(' '.join(l.split()[2:])[:60] for l in out.strip().split('\n')))
