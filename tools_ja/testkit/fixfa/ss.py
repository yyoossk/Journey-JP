import sys; sys.path.insert(0,'/tmp/fixfa'); from fa import *
fs=[]
for st in sys.argv[2].split(','):
    for v in sys.argv[1].split(','):
        g=G(v,st); g.run(int(sys.argv[3]) if len(sys.argv)>3 else 30); fs.append(g.sh('ss_'+st)); g.close()
big(fs,'/tmp/fixfa/_ss.png',len(sys.argv[1].split(',')),1)
