from common import *
def dump(d,a,n):
  for o in range(a,a+n,16): print('%07X'%o, d[o:o+16].hex(' '), repr(dec(bytes(c if c!=0xff else 0 for c in d[o:o+16]))))
if __name__=='__main__':
  import sys
  d = OLD if sys.argv[1]=='o' else NEW
  dump(d,int(sys.argv[2],16),int(sys.argv[3],16))
