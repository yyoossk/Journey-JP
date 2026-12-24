import pickle, sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
from h import *
from romscan import find_refs
R = find_refs(N)
pickle.dump(dict(R), open('/tmp/bagport/refsN.pkl','wb'))
print(len(R))
