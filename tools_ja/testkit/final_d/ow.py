import sys,re,glob,hashlib
from PIL import Image
names=sys.argv[2:]; out=sys.argv[1]
fs=[]
for n in names:
    try: L=[l for l in open('/tmp/final_d/shots/Q_%s_jp.lst'%n).read().split('\n') if l]
    except: continue
    bt=[l for l in L if '_bt_' in l]
    keep=[l for l in L if '_bt_' not in l]
    # battle: keep frames whose bottom text has "しょうぶに" i.e. last ones: keep last 3 per target
    by={}
    for l in bt: by.setdefault(re.search(r'_(\d\d)_bt_',l).group(1),[]).append(l)
    for k,v in by.items(): keep+=v[:1]+v[-3:]
    keep.sort(key=lambda l:(int(re.search(r'_(\d\d)_(?:bt_)?jp',l).group(1)),'_bt_' in l,l))
    fs+=keep
cols=8;per=64
for p in range(0,len(fs),per):
    ch=fs[p:p+per]
    im=Image.new('RGB',(241*cols,161*((len(ch)+cols-1)//cols)),(60,60,60))
    for i,f in enumerate(ch): im.paste(Image.open(f).convert('RGB'),((i%cols)*241,(i//cols)*161))
    im.save('/tmp/final_d/shots/O_%s_%d.png'%(out,p//per))
print(len(fs),(len(fs)+per-1)//per)
