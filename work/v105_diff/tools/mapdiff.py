import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct,hashlib
sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from fr_align import find_map_groups,isp,is_header,u32,R
from charmap import dec
def maps(d):
    T,k=find_map_groups(d); gs=[u32(d,T+4*i)-R for i in range(k)]; out={}
    for gi,g in enumerate(gs):
        j=0
        while True:
            p=g+4*j
            if j and p in gs: break
            v=u32(d,p)
            if not isp(d,v) or not is_header(d,v-R): break
            out[(gi,j)]=v-R; j+=1
    return out
def mask(b):
    b=bytearray(b)
    for i in range(len(b)-3):
        v=struct.unpack_from('<I',b,i)[0]
        if 0x08000000<=v<0x0a000000: b[i:i+4]=b'PPPP'
    return bytes(b)
def script_sig(d,a,depth=0,seen=None):
    # first 200 bytes masked, plus text of pointed strings
    if seen is None: seen=set()
    if a in seen or depth>3 or not (0<=a<len(d)-4): return ''
    seen.add(a)
    raw=d[a:a+160]
    e=raw.find(b'\x02')  # 'end' opcode heuristic
    seg=raw[:e+1] if e>=0 else raw
    sig=mask(seg).hex()
    for i in range(len(seg)-3):
        v=u32(d,a+i)-R
        if 0<=v<len(d) and 0x200000<v:
            t=d[v:v+400]; f=t.find(b'\xff')
            if f>2:
                try:
                    s=dec(t[:f]); 
                    if sum(c.isascii() and c.isalpha() for c in s)>len(s)*0.5 and not any(ord(c)>0x3000 for c in s) and not s.startswith(('\\n',)): sig+='|T:'+s
                except: pass
    return sig
def ev(d,h):
    e=u32(d,h+4)-R
    no,nw,nc,nb=d[e:e+4]
    L=[u32(d,e+4+4*k)-R for k in range(4)]
    objs=[];warps=[];coords=[];bgs=[]
    for k in range(no):
        o=L[0]+24*k; objs.append((d[o+1],struct.unpack_from('<hh',d,o+4),d[o+8:o+16].hex(),struct.unpack_from('<H',d,o+20)[0],script_sig(d,u32(d,o+16)-R)))
    for k in range(nw):
        o=L[1]+8*k; warps.append((struct.unpack_from('<hh',d,o),d[o+4:o+8].hex()))
    for k in range(nc):
        o=L[2]+16*k; coords.append((struct.unpack_from('<hhB',d,o),d[o+6:o+12].hex(),script_sig(d,u32(d,o+12)-R)))
    for k in range(nb):
        o=L[3]+12*k; bgs.append((struct.unpack_from('<hhB',d,o),d[o+5],script_sig(d,u32(d,o+8)-R) if d[o+5]<5 else d[o+8:o+12].hex()))
    # map scripts
    ms=u32(d,h+8)-R; mss=[]
    for k in range(20):
        if d[ms+5*k]==0: break
        t=d[ms+5*k]; p=u32(d,ms+5*k+1)-R
        if t in (2,4):
            for m in range(30):
                if u32(d,p+8*m)&0xFFFF==0: break
                mss.append((t,d[p+8*m:p+8*m+4].hex(),script_sig(d,u32(d,p+8*m+4)-R)))
        else: mss.append((t,script_sig(d,p)))
    # layout blocks hash
    lay=u32(d,h)-R; w,hh=struct.unpack_from('<ii',d,lay); bp=u32(d,lay+12)-R
    blocks=hashlib.md5(d[bp:bp+2*w*hh]).hexdigest() if 0<bp<len(d) and 0<w*hh<20000 else None
    enc=u32(d,h+0x10)  # unused
    return dict(objs=objs,warps=warps,coords=coords,bgs=bgs,ms=mss,blocks=(w,hh,blocks))
d4=open(f'{JJP_ROOT}/roms/journey_v104.gba','rb').read()
d5=open(f'{JJP_ROOT}/roms/journey_v105.gba','rb').read()
m4=maps(d4); m5=maps(d5)
print('maps',len(m4),len(m5))
for k in (sorted(set(m4)|set(m5)) if len(sys.argv)==1 else []):
    if k not in m4 or k not in m5: print(k,'only in', 'v105' if k in m5 else 'v104'); continue
    a=ev(d4,m4[k]); b=ev(d5,m5[k])
    diffs=[f for f in a if a[f]!=b[f]]
    if diffs:
        det=[]
        for f in diffs:
            if f=='blocks': det.append('blocks')
            else: det.append('%s %d->%d'%(f,len(a[f]),len(b[f])) + ('' if len(a[f])!=len(b[f]) else ' idx'+str([i for i in range(len(a[f])) if a[f][i]!=b[f][i]][:8])))
        print(k,'; '.join(det))

def show(k):
    a=ev(d4,m4[k]); b=ev(d5,m5[k])
    for f in a:
        if a[f]!=b[f]:
            for i in range(max(len(a[f]),len(b[f]))):
                x=a[f][i] if i<len(a[f]) else None; y=b[f][i] if i<len(b[f]) else None
                if x!=y: print(f,i,'\n 4:',str(x)[:600],'\n 5:',str(y)[:600])
if len(sys.argv)>1 and sys.argv[1]!='all':
    for s in sys.argv[1:]:
        g,i=map(int,s.split(',')); print('==',s); show((g,i))

def brief(k):
    a=ev(d4,m4[k]); b=ev(d5,m5[k]); out=[]
    for f in a:
        if a[f]==b[f]: continue
        if f=='blocks': out.append('  blocks changed'); continue
        for i in range(max(len(a[f]),len(b[f]))):
            x=a[f][i] if i<len(a[f]) else None; y=b[f][i] if i<len(b[f]) else None
            if x==y: continue
            def texts(z):
                s=str(z); return set(t.split("'")[0] for t in s.split('|T:')[1:]) if z else set()
            tx,ty=texts(x),texts(y)
            out.append('  %s[%d] %s'%(f,i, ('NEW '+str(y)[:300]) if x is None else ('GONE' if y is None else '')))
            if x is not None and y is not None:
                if isinstance(x,tuple) and x[:2]!=y[:2]: out.append('    pos/hdr %s -> %s'%(x[:4] if f=='objs' else x[:2], y[:4] if f=='objs' else y[:2]))
                for t in sorted(ty-tx): out.append('    +T '+t[:220])
                for t in sorted(tx-ty): out.append('    -T '+t[:220])
                if tx==ty and str(x)!=str(y): out.append('    (bytes only)')
    return out
if len(sys.argv)>1 and sys.argv[1]=='all':
    T,k=None,None
    for line in open(f'{JJP_SCR}/v105work/mapdiff.txt'):
        if line.startswith('('):
            g,i=eval(line.split(')')[0]+')'); print('==',(g,i)); print('\n'.join(brief((g,i))))
