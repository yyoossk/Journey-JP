import sys,os
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
from check_tr import read_tr
R='/home/claude/Journey-JP/tr/'
name=sys.argv[1]
src=read_tr(R+'src/'+name); jp=R+'ja/'+name
old=read_tr(jp) if os.path.exists(jp) else {}
print([k for k in src if k not in old])
