import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import os
import re,glob,os,sys
sys.path.insert(0,f'{JJP_SCR}/e_work')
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
