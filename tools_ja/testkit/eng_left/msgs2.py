import sys, struct; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
from PIL import Image
SCR=0x0203E800; P=lambda v: struct.pack('<I',v)
def run(b, n, out):
    g=GBA('/tmp/eng.gba'); g.load_state('/tmp/fdx/ss/bag0_jp.ss'); g.run(20)
    for i,x in enumerate(b): g.w8(SCR+i,x)
    g.call(0x0822711D,SCR); fs=[]
    for k in range(n):
        g.run(120); f='/tmp/engl/%s_%d.png'%(out,k); g.shot(f); fs.append(f); g.press('a'); 
    g.close(); return fs
fs=[]
fs+=run(b'\x16\x04\x80\x04\x00\x25\x55\x02\x0f\x00'+P(0x083C3F09)+b'\x09\x04\x02',3,'fan4')
fs+=run(b'\x16\x04\x80\x06\x00\x25\x55\x02\x0f\x00'+P(0x083C3F09)+b'\x09\x04\x02',3,'fan6')
fs+=run(b'\x80\x00\x01\x00\x0f\x00'+P(0x089BBBD8)+b'\x09\x05\x02',1,'toss')
ims=[Image.open(f) for f in fs]; W,H=ims[0].size
c=Image.new('RGB',(W*4,H*2))
for i,im in enumerate(ims): c.paste(im,((i%4)*W,(i//4)*H))
c.save('/tmp/engl/msgs2.png')
