import sys, os
sys.path.insert(0, '/home/claude/Journey-JP/tools_ja')
import build as B
r = B.Rom(open(B.SRC, 'rb').read())
class FT:
    def strings(s, n): return []
miss=[]
print(B.patch_names(r, FT(), *B.load_names(), miss), len(miss))
import collections; print(collections.Counter(m[0] for m in miss)); print(miss[:10])
