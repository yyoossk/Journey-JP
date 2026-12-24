"""python3 review.py PREFIX [PREFIX...] -> /tmp/play104_b/rv/<first>_NN.png（下の 104 ドットだけ、3列）と topdiff"""
import sys, glob, os
from PIL import Image, ImageChops
D = '/tmp/play104_b/'
os.makedirs(D + 'rv', exist_ok=True)
def ndiff(a, b):
    bb = ImageChops.difference(a, b).convert('L').point(lambda v: 255 if v > 24 else 0)
    return sum(1 for v in bb.getdata() if v)
def white(im):
    return sum(1 for p in im.crop((0, 40, 240, 160)).getdata() if p[0] >= 248 and p[1] >= 248 and p[2] >= 248)
ALL = os.environ.get('ALL')
pairs = []
for pre in sys.argv[1:]:
    for f in sorted(glob.glob(D + 'shots/%s*_en.png' % pre)):
        j = f[:-7] + '_jp.png'
        if os.path.exists(j): pairs.append((f, j))
keep, top = [], []
last = None
for e, j in pairs:
    E, J = Image.open(e).convert('RGB'), Image.open(j).convert('RGB')
    eb, jb = E.crop((0, 56, 240, 160)), J.crop((0, 56, 240, 160))
    if not ALL and white(E) < 1500 and white(J) < 1500: continue
    if ndiff(eb, jb) < 30: continue
    if last and ndiff(jb, last[1]) < 30 and ndiff(eb, last[0]) < 30: continue
    last = (eb, jb)
    keep.append((eb, jb, os.path.basename(e)[:-7]))
    if ndiff(E.crop((0, 0, 240, 56)), J.crop((0, 0, 240, 56))) > 400: top.append((e, j))
name = sys.argv[1].rstrip('_')
C, R = 3, 10
from PIL import ImageDraw
for p in range(0, len(keep), C * R):
    ch = keep[p:p + C * R]
    im = Image.new('RGB', (C * 488, ((len(ch) + C - 1) // C) * 116), (60, 60, 60))
    dr = ImageDraw.Draw(im)
    for i, (eb, jb, nm) in enumerate(ch):
        x, y = (i % C) * 488, (i // C) * 116
        im.paste(eb, (x, y + 12)); im.paste(jb, (x + 242, y + 12)); dr.text((x + 2, y), nm, fill=(255, 255, 0))
    im.save(D + 'rv/%s_%02d.png' % (name, p // (C * R)))
print('kept', len(keep), 'of', len(pairs), 'pages', (len(keep) + C * R - 1) // (C * R), 'topdiff', len(top))
for e, j in top[:40]: print('TOP', os.path.basename(e))
