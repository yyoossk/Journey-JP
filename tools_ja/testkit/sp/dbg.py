import pickle,sys,numpy as np
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
import reclaim
z=pickle.load(open('/tmp/sp/dump.pkl','rb'))
class Rr: pass
r=Rr(); r.d=bytearray(z['d']); r.src=open('/home/claude/Journey-JP/roms/journey_v104.gba','rb').read()
class T: pass
tw=T(); tw.refs=z['refs']; tw.done=dict(z['done']); tw.protect=z['protect']
avoid=[(0,0x2DD508),(0x1FF0400,0x2000000),(0x11E47A8,0x1235FB8),(0x1FF03BC,0x1FF03DC)]
ur=[(0x2DD508,0x49D5E8),(0x11E47A8,0x11FCA17),(0x1FF0400,0x1FF6690)]
iv,st0=reclaim.collect(r,tw,0x2DD508,avoid,ur) if 0 else (z['iv'],None)
nf,pk,st=reclaim.repack(r,tw,iv,0x2DD508,avoid,ur,0x2DD508,0x49D5E8)
print(st)
