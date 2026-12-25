import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import re,sys
sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from dump import *
def norm(lines):
    out=[]
    for l in lines:
        if l.startswith('---'): continue
        l=re.sub(r"^  [0-9A-F]{7} ",'  ',l)
        l=re.sub(r"'0x[89][0-9a-f]{6}'","'PTR'",l)
        # args hex: replace 4-byte pointers
        def rp(m):
            h=m.group(0); res=''; i=0
            while i<len(h):
                if i%2==0 and i+8<=len(h) and h[i+6:i+8] in ('08','09') : res+='<P>'; i+=8
                else: res+=h[i]; i+=1
            return res
        parts=l.split(' ')
        if len(parts)>3 and re.fullmatch(r'[0-9a-f]+',parts[3] if l.startswith('  ') else ''): pass
        l=re.sub(r'(?<= )[0-9a-f]{8,}(?= |$)',rp,l)
        out.append(l)
    return out
if __name__=='__main__':
    a=load('journey.gba'); b=load('journey_v104.gba'); A=groups(a); B=groups(b)
    import difflib
    for k in sorted(A):
        try:
            na=norm(dumpmap(a,A,k)); nb=norm(dumpmap(b,B,k))
        except Exception as e:
            print(k,'ERR',e); continue
        if na!=nb:
            print('#### MAP',k,'sect',hex(a[A[k]+0x14]))
            for l in difflib.unified_diff(na,nb,lineterm='',n=1):
                if l.startswith(('---','+++')): continue
                print(l[:220])
