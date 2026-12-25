import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os, subprocess, re
skip = set(x for x in sys.argv[1].split(',') if x) if len(sys.argv) > 1 else set()
mine = {'more_gfx', 'bag_gfx', 'misc_fixes', 'final_fixes', 'bag_info_fixes', 'ptr_audit_fix'}
for it in range(40):
    code = rf'''
import sys, traceback
sys.path.insert(0, 'tools_ja')
import build
cur = [None]
orig = build.step
def step(name):
    cur[0] = name
    return orig(name)
build.step = step
build.OUT = '{JJP_SCR}/bagport/jp.gba'
try:
    build.main()
except BaseException as e:
    traceback.print_exc()
    print('@@FAIL', cur[0])
'''
    env = dict(os.environ, JP_SKIP=','.join(sorted(skip)))
    p = subprocess.run([sys.executable, '-c', code], cwd=f'{JJP_ROOT}', env=env, capture_output=True, text=True)
    out = p.stdout + p.stderr
    m = re.search(r'@@FAIL (\S+)', out)
    if not m:
        open(f'{JJP_SCR}/bagport/build.log', 'w').write(out)
        print('OK skip=', sorted(skip))
        break
    name = m.group(1)
    print('fail', name, out.strip().split('\n')[-3][:200])
    if name in mine or name == 'None':
        open(f'{JJP_SCR}/bagport/build.log', 'w').write(out)
        print(out[-3000:])
        break
    skip.add(name)
