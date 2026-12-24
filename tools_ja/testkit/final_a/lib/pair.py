import sys,os; sys.path.insert(0,'/tmp/final_a/lib'); from fa import big
pre=sys.argv[1]; cols=int(sys.argv[2]) if len(sys.argv)>2 else 4; sc=int(sys.argv[3]) if len(sys.argv)>3 else 1
vs=(sys.argv[4] if len(sys.argv)>4 else 'en,jp').split(',')
fs=[]; i=0
while True:
    L=['/tmp/final_a/shots/%s%02d_%s.png'%(pre,i,v) for v in vs]
    ex=[f for f in L if os.path.exists(f)]
    if not ex: break
    fs+=[f if os.path.exists(f) else ex[0] for f in L]; i+=1
big(fs,'/tmp/final_a/pairs/_%s.png'%pre,cols,sc); print(i)
