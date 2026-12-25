import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
SCR=0x0203E800
def run_script(rom, st, b, shots, prefix):
    g=GBA(rom); g.load_state(st); g.run(20)
    for i,x in enumerate(b): g.w8(SCR+i,x)
    g.call(0x0822711D,SCR)
    for k,(frames,key) in enumerate(shots):
        g.run(frames)
        g.shot('%s_%d.png'%(prefix,k))
        if key: g.press(key); 
    g.close()
P=lambda v: struct.pack('<I',v)
if __name__=='__main__':
    rom=sys.argv[1]; st=sys.argv[2]; which=sys.argv[3]
    if which=='spray':
        b=b'\x6a\x04'+P(0x0841AF1F)+b'\x0f\x00'+P(0x0841B007)+b'\x09\x03\x6b\x02'
    elif which=='dexnav':
        b=P(0)[:0]+b'\x0f\x00'+P(0x0843EFCF)+b'\x09\x03\x02'
    elif which=='code':
        b=b'\x6a\x0f\x00'+P(0x0843F5A3)+b'\x09\x04\x6b\x02'
    elif which=='money':
        # bufferstring? STR_VAR は 上の 文で {FD 01}=プレイヤー、{FD 02}=STR_VAR_1 に 数
        b=b'\x6a\x0f\x00'+P(0x088D6D0C)+b'\x09\x04\x6b\x02'
    run_script(rom, st, b, [(90,None),(60,'A'),(60,None)], f'{JJP_TK}/eng_left'+which)
