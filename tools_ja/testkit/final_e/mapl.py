import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import struct,collections
d=open(__import__('os').environ.get('JP_ROM',f'{JJP_SCR}/jpfinal2.gba'),'rb').read()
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
