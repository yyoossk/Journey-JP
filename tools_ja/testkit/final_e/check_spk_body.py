import os
import re,glob,os,sys
sys.path.insert(0,'/tmp/e_work')
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check_spk.py')).read().split('pairs=collections')[0])
names={}
for l in open(R+'/trainer_names_fr.txt',encoding='utf-8'):
    l=l.strip()
    if ' & ' in l and '=' in l:
        k,v=l.split('=',1);a,b=k.split(' & ');x,y=v.split('と',1);names[a]=x;names[b]=y
for f in sorted(glob.glob(R+'/src/*.txt')):
    b=os.path.basename(f);jf=R+'/ja/'+b
    if not os.path.exists(jf): continue
    E=parse(f);J=parse(jf)
    for a,e in E.items():
        body=re.sub(r'(?:^|(?<=\\p)|(?<=\\n)|(?<=\\l))[A-Z][A-Za-z]{1,10}: ','',e)
        body=re.sub(r'\\[npl]',' ',body)
        for n,jn in names.items():
            if re.search(r'\b%s\b'%re.escape(n),body):
                print(b,a,n,jn,'|',e[:70],'|',J.get(a,'')[:60])
