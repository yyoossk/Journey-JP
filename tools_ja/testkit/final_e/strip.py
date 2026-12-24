import sys,glob,hashlib,os,re
from PIL import Image
SH=os.environ.get('FE_SH','/tmp/final_e/shots')
names=sys.argv[2:]; out=sys.argv[1]
crops=[];seen=set()
for n in names:
    fs=sorted(glob.glob('%s/%s_[0-9][0-9]_jp_*.png'%(SH,n)))
    for f in fs:
        im=Image.open(f).convert('RGB')
        c=im.crop((0,96,240,160))
        # skip if bottom has no white/dark box (pure map): check variance of text region
        h=hashlib.md5(im.crop((0,118,226,156)).tobytes()).hexdigest()
        if h in seen: continue
        seen.add(h)
        # require a textbox: many pixels white-ish or dark-ish uniform in rows 120-150
        px=im.crop((8,118,232,152)).getdata()
        wb=sum(1 for p in px if p[0]>235 and p[1]>235 and p[2]>235)+sum(1 for p in px if p[0]<70 and p[1]<70 and p[2]<80)
        if wb<len(px)*0.5: continue
        crops.append((c,os.path.basename(f)))
print(len(crops))
per=60
for pg in range(0,len(crops),per):
    W=Image.new('RGB',(4*242,15*66),(255,0,255))
    for i,(c,_) in enumerate(crops[pg:pg+per]):
        W.paste(c,((i%4)*242,(i//4)*66))
    W.save('%s_%d.png'%(out,pg//per))
    with open('%s_%d.txt'%(out,pg//per),'w') as fo:
        for i,(_,n) in enumerate(crops[pg:pg+per]): fo.write('%d %s\n'%(i,n))
