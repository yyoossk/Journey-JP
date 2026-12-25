import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
from PIL import Image
SCR=0x0203E800; P=lambda v: struct.pack('<I',v)
def run(b, n, out):
    g=GBA(JJP_ROM); g.load_state(f'{JJP_SCR}/fdx/ss/bag0_jp.ss'); g.run(20)
    for i,x in enumerate(b): g.w8(SCR+i,x)
    g.call(0x0822711D,SCR); fs=[]
    for k in range(n):
        g.run(120); f=f'{JJP_TK}/eng_left%s_%d.png'%(out,k); g.shot(f); fs.append(f); g.press('a'); 
    g.close(); return fs
fs=[]
fs+=run(b'\x16\x04\x80\x04\x00\x25\x55\x02\x0f\x00'+P(0x083C3F09)+b'\x09\x04\x02',3,'fan4')
fs+=run(b'\x16\x04\x80\x06\x00\x25\x55\x02\x0f\x00'+P(0x083C3F09)+b'\x09\x04\x02',3,'fan6')
fs+=run(b'\x80\x00\x01\x00\x0f\x00'+P(0x089BBBD8)+b'\x09\x05\x02',1,'toss')
ims=[Image.open(f) for f in fs]; W,H=ims[0].size
c=Image.new('RGB',(W*4,H*2))
for i,im in enumerate(ims): c.paste(im,((i%4)*W,(i//4)*H))
c.save(f'{JJP_SCR}/engl/msgs2.png')
