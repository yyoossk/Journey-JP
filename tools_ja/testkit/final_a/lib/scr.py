import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from fa import *
BUF=0x0203F000
MAPH=0x2005298
def wbytes(g,a,b):
    b=bytes(b)+b'\x00'*((4-len(b)%4)%4)
    for i in range(0,len(b),4): g.w32(a+i,struct.unpack_from('<I',b,i)[0])
_cnt=[0]
def run_script_ms(g,b,frames=30):
    _cnt[0]+=1; val=_cnt[0]&0x7FFF
    var=0x4005
    scr=b'\x16'+struct.pack('<HH',var,val+0x8000)+bytes(b)+b'\x02'
    S=BUF+0x40
    wbytes(g,S,scr)
    tab=struct.pack('<HHI',var,0,S)+b'\x00\x00\x00\x00'
    wbytes(g,BUF+0x20,tab)
    wbytes(g,BUF,b'\x02'+struct.pack('<I',BUF+0x20)+b'\x00')
    # VAR_TEMP_5 = 0 so it fires
    sb=g.r32(0x30054dc); g.w16(sb+0x139C+2*(var-0x4000),0)
    old=g.r32(MAPH+8); g.w32(MAPH+8,BUF)
    g.run(max(frames,3))
    g.w32(MAPH+8,old)
def additems(g,ids,cnt):
    ids=list(ids)
    for k in range(0,len(ids),100):
        run_script(g,b''.join(b'\x44'+struct.pack('<HH',i,cnt) for i in ids[k:k+100]),10)
def setflags(g,fl):
    fl=list(fl)
    for k in range(0,len(fl),300):
        run_script(g,b''.join(b'\x29'+struct.pack('<H',f) for f in fl[k:k+300]),10)

def run_script(g,b,frames=30):
    b=bytes(b)+b'\x02'
    wbytes(g,BUF+0x40,b)
    for _ in range(3000):
        pc=g.pc()
        if 0x08001000<=pc<0x0A000000 and int(g.cmd('reg',13),16)<0x03007E80: break
        g.bp(0,37,'/dev/null')
    g.call(0x0822711D,BUF+0x40); g.run(frames)
