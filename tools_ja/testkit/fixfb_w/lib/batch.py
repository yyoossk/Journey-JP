import sys,subprocess
sys.path.insert(0,'/tmp/fixfb_w/lib'); from j import map_warps, first_obj
st=sys.argv[1]
for spec in sys.argv[2:]:
    name,sp=spec.split('=')
    v=list(map(int,sp.split(',')))
    if len(v)==2:
        ws=map_warps(*v)
        if v[0]==37:
            ws=[w for w in ws if w[5]>=40] or ws
        if ws: v+=[ws[0][0],ws[0][1]]
        else:
            o=first_obj(*v); v+=[o[0],o[1]+1]
    r=subprocess.run(['timeout','900','python3','/tmp/fixfb_w/lib/sweep.py',st,name,','.join(map(str,v))],capture_output=True,text=True)
    print(name,v,r.returncode,r.stderr[-300:],flush=True)
