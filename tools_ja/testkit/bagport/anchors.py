import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import pickle, re
from h import *
R = pickle.load(open(f'{JJP_SCR}/bagport/refsN.pkl','rb'))
CODE_END = 0x2A8B00
d = N
# literal slot -> loads
lits = {}
for a in range(0, CODE_END, 2):
    h = struct.unpack_from('<H', d, a)[0]
    if h >> 11 == 9:
        rd = (h >> 8) & 7
        t = ((a + 4) & ~3) + (h & 0xff) * 4
        if t + 4 <= len(d):
            lits.setdefault(t, []).append((a, rd))
def decode_insn(h):
    return h
out = []
for t, ps in R.items():
    for p in ps:
        if p % 4 or p >= CODE_END or p not in lits: continue
        txt = d[t:t+40]
        e = txt.find(b'\xff')
        if e <= 0: continue
        try: st = dec(txt[:e])
        except Exception: continue
        # plausible english: mostly letters
        letters = sum(1 for c in txt[:e] if 0xBB <= c <= 0xEE or c == 0)
        if letters < e * 0.7 or e < 3: continue
        for a, rd in lits[p]:
            # scan forward 14 insns for offset use of rd
            sus = []
            cur = rd
            for k in range(1, 16):
                q = a + 2 * k
                h = struct.unpack_from('<H', d, q)[0]
                # adds rX, rd, #imm3 : 0001110 imm3 rn rd
                if h >> 9 == 0b0001110 and ((h >> 3) & 7) == cur and (h >> 6) & 7:
                    sus.append('%X adds #%d' % (q, (h >> 6) & 7))
                # adds rd,#imm8
                if h >> 11 == 0b00110 and ((h >> 8) & 7) == cur and h & 0xff:
                    sus.append('%X adds #0x%X' % (q, h & 0xff))
                # ldr/ldrb/ldrh [rn,#imm]
                if h >> 13 == 0b011 or h >> 12 == 0b1000:
                    rn = (h >> 3) & 7
                    imm = (h >> 6) & 31
                    if rn == cur and imm:
                        sus.append('%X ldst [r%d,#%d]' % (q, rn, imm))
                # add rd, rm (hi reg form 01000100)
                if h >> 8 == 0b01000100:
                    rdn = (h & 7) | ((h >> 4) & 8); rm = (h >> 3) & 15
                    if rdn == cur or rm == cur: sus.append('%X add hi' % q)
                # adds rd, rn, rm
                if h >> 9 == 0b0001100 and (((h >> 3) & 7) == cur or ((h >> 6) & 7) == cur):
                    sus.append('%X adds reg' % q)
                if h >> 11 in (0x1E, 0x1F) or h >> 8 in (0x47,) or h >> 12 == 0xD:
                    break
            if sus:
                out.append((p, t, st, a, sus))
for p, t, st, a, sus in sorted(out):
    print('%X -> %X %-30r ldr@%X %s' % (p, t, st[:30], a, sus))
print(len(out))
