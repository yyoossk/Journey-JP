import pickle,struct,subprocess,re
exec(open('/tmp/engl/gims.py').read().split('for r in res')[0])
allb=pickle.load(open('/tmp/engl/allb.pkl','rb'))
def consts(f):
    o=f-0x08000000; out=[]
    for i in range(0,40,2):
        h=rom[o+i]|rom[o+i+1]<<8
        if h&0xF800 in (0x2800,0x3800): out.append(h&0xFF)
        if h==0x4770: break
    return out
for a,f,c,s in res:
    cs=consts(int(f,16))
    print(a,f,[hex(x) for x in cs],[allb.get(x,0) for x in cs],s)
