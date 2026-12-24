import sys, os, subprocess, re
skip = set(x for x in sys.argv[1].split(',') if x) if len(sys.argv) > 1 else set()
mine = {'more_gfx', 'bag_gfx', 'misc_fixes', 'final_fixes', 'bag_info_fixes', 'ptr_audit_fix'}
for it in range(40):
    code = r'''
import sys, traceback
sys.path.insert(0, 'tools_ja')
import build
cur = [None]
orig = build.step
def step(name):
    cur[0] = name
    return orig(name)
build.step = step
build.OUT = '/tmp/bagport/jp.gba'
try:
    build.main()
except BaseException as e:
    traceback.print_exc()
    print('@@FAIL', cur[0])
'''
    env = dict(os.environ, JP_SKIP=','.join(sorted(skip)))
    p = subprocess.run([sys.executable, '-c', code], cwd='/home/claude/Journey-JP', env=env, capture_output=True, text=True)
    out = p.stdout + p.stderr
    m = re.search(r'@@FAIL (\S+)', out)
    if not m:
        open('/tmp/bagport/build.log', 'w').write(out)
        print('OK skip=', sorted(skip))
        break
    name = m.group(1)
    print('fail', name, out.strip().split('\n')[-3][:200])
    if name in mine or name == 'None':
        open('/tmp/bagport/build.log', 'w').write(out)
        print(out[-3000:])
        break
    skip.add(name)
