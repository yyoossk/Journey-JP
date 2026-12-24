import struct,collections
d=open(__import__('os').environ.get('JP_ROM','/tmp/jpfinal2.gba'),'rb').read()
B=0x133CA28-4*37
def p(a): return struct.unpack_from('<I',d,a)[0]
groups={}
for g in range(34,37+39):
  a=p(B+4*g)
  if 0x8000000<=a<0xA000000: groups[g]=a&0x1FFFFFF
starts=set(groups.values())|{B}
MAPS={}
for gi,ga in groups.items():
  n=0
  while True:
    if n and ga+4*n in starts: break
    h=p(ga+4*n)
    if not (0x8000000<=h<0xA000000): break
    h&=0x1FFFFFF
    if not (0x8000000<=p(h)<0xA000000): break
    MAPS[(gi,n)]=h; n+=1
if __name__=='__main__':
  sec=collections.defaultdict(list)
  for k,h in MAPS.items(): sec[d[h+0x14]].append(k)
  for s in sorted(sec): print(hex(s),sorted(sec[s])[:40])
