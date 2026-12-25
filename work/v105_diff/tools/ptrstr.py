import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,numpy as np
sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from charmap import dec
def strs(path,hi):
    d=open(path,'rb').read()
    a=np.frombuffer(d,dtype=np.uint8).astype(np.uint32)
    v=a[:-3]|(a[1:-2]<<8)|(a[2:-1]<<16)|(a[3:]<<24)
    m=(v>=0x08000000)&(v<0x08000000+hi)
    T=np.unique(v[m]-0x08000000)
    out={}
    for t in T.tolist():
        if t<0x200000: continue
        e=d.find(b'\xff',t,t+3000)
        if e<0 or e-t<3: continue
        if d[t-1] not in (0xFF,0x00,0x02,0x03,0x01): continue
        s=d[t:e]
        L=sum(1 for b in s if 0xBB<=b<=0xEE)
        if L<3 or L<len(s)*0.5: continue
        try: x=dec(s)
        except: continue
        out.setdefault(x,t)
    return out
s4=strs(f'{JJP_ROOT}/roms/journey_v104.gba',0x1ff03dc)
s5=strs(f'{JJP_ROOT}/roms/journey_v105.gba',0x1f2e4a8)
b4='\x00'+'\x00'.join(s4)+'\x00'; b5='\x00'+'\x00'.join(s5)+'\x00'
new=sorted((a,t) for t,a in s5.items() if t not in s4 and (t+'\x00') not in b4)
gone=sorted((a,t) for t,a in s4.items() if t not in s5 and (t+'\x00') not in b5)
print(len(s4),len(s5),len(new),len(gone))
with open('pnew.txt','w') as f:
    for a,t in new: f.write('0x%X\t%s\n'%(a,t))
with open('pgone.txt','w') as f:
    for a,t in gone: f.write('0x%X\t%s\n'%(a,t))
