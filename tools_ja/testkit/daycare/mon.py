# ボックスの ポケモン（80 バイト）の 読み書き（けいけんちの 書きかえ・SaveBlock の中の さがし）
import struct
PERM=['GAEM','GAME','GEAM','GEMA','GMAE','GMEA','AGEM','AGME','AEGM','AEMG','AMGE','AMEG','EGAM','EGMA','EAGM','EAMG','EMGA','EMAG','MGAE','MGEA','MAGE','MAEG','MEGA','MEAG']
def dec(m):
    pid,otid=struct.unpack_from('<II',m,0); key=pid^otid
    raw=bytearray(48)
    for k in range(12): struct.pack_into('<I',raw,4*k,struct.unpack_from('<I',m,0x20+4*k)[0]^key)
    o=PERM[pid%24]
    sub={c:raw[12*i:12*i+12] for i,c in enumerate(o)}
    sp,item,exp=struct.unpack_from('<HHI',sub['G'],0)
    return dict(pid=pid,species=sp,item=item,exp=exp,raw=raw,order=o,sub=sub)
def enc_set_exp(m,exp):
    m=bytearray(m); pid,otid=struct.unpack_from('<II',m,0); key=pid^otid
    d=dec(m); raw=d['raw']; i=d['order'].index('G')
    struct.pack_into('<I',raw,12*i+4,exp)
    ck=sum(struct.unpack_from('<24H',raw))&0xFFFF
    struct.pack_into('<H',m,0x1C,ck)
    for k in range(12): struct.pack_into('<I',m,0x20+4*k,struct.unpack_from('<I',raw,4*k)[0]^key)
    return bytes(m)
def valid(m):
    if len(m)<80: return False
    pid,otid=struct.unpack_from('<II',m,0)
    if pid==0 and otid==0: return False
    d=dec(m); ck=sum(struct.unpack_from('<24H',d['raw']))&0xFFFF
    return ck==struct.unpack_from('<H',m,0x1C)[0] and d['species']!=0
def scan(b):
    out=[]
    for i in range(0,len(b)-80,4):
        if valid(b[i:i+80]): out.append((i,dec(b[i:i+80])))
    return out
